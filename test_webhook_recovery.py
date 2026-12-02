import datetime as dt
import unittest
from unittest.mock import Mock
from discord_threads import ApiError
import test_service as fixtures
from webhook_recovery import WebhookRecovery


class RecoveryTests(unittest.TestCase):
    setUp = fixtures.ServiceTests.setUp
    tearDown = fixtures.ServiceTests.tearDown
    send = fixtures.ServiceTests.send

    def test_failed_deliveries_recover_but_received_and_other_repos_do_not(self):
        now=dt.datetime(2026,11,2,12,tzinfo=dt.timezone.utc).timestamp()
        api=Mock(last_link='')
        guid='aaaaaaaa-bbbb-cccc-dddd-000000000001'
        row={'id':10,'guid':guid,'delivered_at':'2026-11-02T11:00:00Z','status_code':0,
             'installation_id':101,'repository_id':11,'event':'issue_comment'}
        api.call.return_value=[row,dict(row,id=11,guid='aaaaaaaa-bbbb-cccc-dddd-000000000002',repository_id=999),
                               dict(row,id=12,guid='aaaaaaaa-bbbb-cccc-dddd-000000000003',status_code=202)]
        self.service.tokens=Mock()
        self.service.tokens.app_api.return_value=api
        recovery=WebhookRecovery(self.service,clock=lambda:now)
        self.assertEqual(recovery.check(),1)
        api.call.assert_any_call('POST','/app/hook/deliveries/10/attempts')
        self.assertEqual(recovery.check(),0)
        self.send(delivery=guid)
        recovery.clock=lambda:now+4000
        self.assertEqual(recovery.check(),0)

    @staticmethod
    def failed_delivery(identity, delivered_at='2026-11-02T11:00:00Z'):
        return {'id': identity, 'guid': f'aaaaaaaa-bbbb-cccc-dddd-{identity:012d}',
                'delivered_at': delivered_at, 'status_code': 500, 'installation_id': 101,
                'repository_id': 11, 'event': 'issue_comment'}

    def recovery(self, rows, failures):
        def call(method, path):
            if method == 'GET':
                return rows
            if path in failures:
                raise failures[path]
            return {}

        api = Mock(last_link='')
        api.call.side_effect = call
        self.service.tokens = Mock()
        self.service.tokens.app_api.return_value = api
        now = dt.datetime(2026, 11, 2, 12, tzinfo=dt.timezone.utc).timestamp()
        return WebhookRecovery(self.service, clock=Mock(return_value=now)), api

    def test_missing_delivery_backs_off_without_blocking_newer_delivery(self):
        oldest = self.failed_delivery(10)
        newer = self.failed_delivery(11, '2026-11-02T11:01:00Z')
        missing = '/app/hook/deliveries/10/attempts'
        available = '/app/hook/deliveries/11/attempts'
        recovery, api = self.recovery([newer, oldest], {missing: ApiError('GitHub', 404)})
        self.assertEqual(recovery.check(), 1)
        posts = [call.args[1] for call in api.call.call_args_list if call.args[0] == 'POST']
        self.assertEqual(posts, [missing, available])
        with self.service.registry.db() as db:
            attempts = db.execute('SELECT attempts FROM webhook_recovery WHERE guid=?', (oldest['guid'],)).fetchone()
        self.assertEqual(attempts, (1,))

        self.assertEqual(self.send(delivery=newer['guid']), 202)
        recovery.clock.return_value += 299
        api.call.reset_mock()
        self.assertEqual(recovery.check(), 0)
        api.call.assert_called_once_with('GET', '/app/hook/deliveries?per_page=100')
        recovery.clock.return_value += 2
        self.assertEqual(recovery.check(), 0)
        api.call.assert_called_with('POST', missing)
        with self.service.registry.db() as db:
            attempts = db.execute('SELECT attempts FROM webhook_recovery WHERE guid=?', (oldest['guid'],)).fetchone()
        self.assertEqual(attempts, (2,))

    def test_missing_deliveries_count_toward_the_request_limit(self):
        rows = [self.failed_delivery(identity) for identity in range(1, 103)]
        failures = {f"/app/hook/deliveries/{row['id']}/attempts": ApiError('GitHub', 404) for row in rows}
        recovery, api = self.recovery(rows, failures)
        self.assertEqual(recovery.check(), 0)
        posts = [call for call in api.call.call_args_list if call.args[0] == 'POST']
        self.assertEqual(len(posts), 100)

    def test_rate_limit_stops_redelivery_and_does_not_mark_an_attempt(self):
        rows = [self.failed_delivery(10), self.failed_delivery(11, '2026-11-02T11:01:00Z')]
        limited = '/app/hook/deliveries/10/attempts'
        recovery, api = self.recovery(rows, {limited: ApiError('GitHub', 429, retry_after=120)})
        with self.assertRaises(ApiError) as raised:
            recovery.check()
        self.assertEqual((raised.exception.status, raised.exception.retry_after), (429, 120))
        posts = [call.args[1] for call in api.call.call_args_list if call.args[0] == 'POST']
        self.assertEqual(posts, [limited])
        with self.service.registry.db() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM webhook_recovery').fetchone()[0], 0)

    def test_milestone_duplicate_is_suppressed_but_remove_then_reassign_survives(self):
        base={'issue':{'number':7,'title':'Title','updated_at':'2026-11-02T11:00:00Z'},
              'milestone':{'id':123,'title':'Launch'},'sender':{'id':9},'action':'milestoned'}
        for index,action in enumerate(('milestoned','milestoned','demilestoned','milestoned')):
            self.assertEqual(self.send(event='issues',delivery=f'aaaaaaaa-bbbb-cccc-dddd-{index:012d}',extra=dict(base,action=action)),202)
        with self.service.registry.db() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM inbox WHERE done=0').fetchone()[0],3)
            self.assertEqual(db.execute('SELECT count(*) FROM inbox WHERE done=1').fetchone()[0],1)


    def test_group_preserves_milestone_remove_then_reassign(self):
        from notification_layout import group_payload
        base={'repository':{'id':11,'full_name':'one/repo'},'issue':{'number':7,'title':'Title','updated_at':'2026-11-02T11:00:00Z'},'milestone':{'id':123}}
        entries=[('issues',dict(base,action=action)) for action in ('milestoned','milestoned','demilestoned','milestoned')]
        self.assertEqual(len(group_payload(entries)['_events']),3)
