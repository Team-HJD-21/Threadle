import copy
import hashlib
import hmac
import json
from pathlib import Path
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlsplit

from cryptography.fernet import Fernet
from account_links import Accounts, command_definition
from account_mentions import MentionPolicy, names, replace
from account_web import AccountWeb
from comment_bridge import CommentBridge, UserApi
from connect_auth import ConnectError
from connect_store import Sessions
from discord_connect import DiscordConnect
from discord_threads import ApiError
from service import Service
from test_connect import settings
from test_service import config


class AccountTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.service = Service(self.root, {'DISCORD_BOT_TOKEN': 'bot', 'GITHUB_APP_WEBHOOK_SECRET': 'app'})
        self.settings = settings()
        self.sessions = Sessions(self.root / 'connect.sqlite3', self.settings.session_key)
        self.clock = Mock(return_value=1000.)
        self.accounts = Accounts(self.service, self.settings, self.sessions.cipher, self.clock)
        self.service.accounts = self.accounts
        self.profile = {'id': 91, 'login': 'alice'}
        self.credential = {'access_token': 'access-secret', 'token_type': 'bearer', 'expires_in': 28800,
                           'refresh_token': 'refresh-secret', 'refresh_token_expires_in': 100000}
        self.binding = self.service.registry.get(self.service.registry.add('team', 11, 'one/repo', 101, 'app', config(1000)))
        self.topic = 'github-thread:one/repo:pr:7'
        with self.service.queue(self.binding).connect() as db:
            db.execute('INSERT INTO links VALUES(?,?,?)', (self.topic, '1002', '7777'))
        self.api = Mock()
        self.api.call.side_effect = self.discord_call
        self.service.discord = lambda: self.api
        self.github = Mock()
        self.github.call.side_effect = self.github_call
        self.bridge = CommentBridge(self.service, self.accounts, self.clock, lambda service, token: self.github)
        self.service.comment_bridge = self.bridge
        self.writes, self.comments = [], []
        self.message = {'id': '8000', 'guild_id': '1000', 'channel_id': '7777', 'author_id': '55',
                        'author': {'id': '55', 'bot': False}, 'content': 'Hello from Discord', 'attachments': []}

    def link(self, discord='55', guild='1000', profile=None, mentions=True, comments=True):
        self.accounts.link(discord, guild, profile or self.profile, self.credential, mentions, comments)

    def discord_call(self, method, path, data=None):
        if method in ('PUT', 'POST'):
            return {'id': '9000'}
        if path == '/oauth2/applications/@me':
            return {'flags': 1 << 19}
        if path.startswith('/guilds/1000/members/'):
            return {'user': {'id': path.rsplit('/', 1)[1]}, 'roles': []}
        if path == '/guilds/1000/roles':
            return [{'id': '1000', 'permissions': str((1 << 10) | (1 << 38))}]
        if path == '/channels/7777':
            return {'id': '7777', 'type': 11, 'guild_id': '1000', 'parent_id': '1002', 'thread_metadata': {}}
        if path == '/channels/1002':
            return {'id': '1002', 'type': 0, 'guild_id': '1000', 'permission_overwrites': []}
        if '/messages/' in path:
            return {'id': path.rsplit('/', 1)[1], 'author': {'id': '55'}}
        raise AssertionError(path)

    def github_call(self, method, path, data=None):
        if path == '/user' or path == '/users/alice':
            return self.profile
        if path == '/repositories/11':
            return {'id': 11, 'full_name': 'one/repo'}
        if path.startswith('/repos/one/repo/issues/7/comments?'):
            return self.comments
        if method == 'GET' and path == '/repos/one/repo/issues/7':
            return {'number': 7, 'pull_request': {'url': 'pr'}, 'locked': False}
        if method == 'POST' and path == '/repos/one/repo/issues/7/comments':
            self.writes.append(data)
            return {'id': 44, 'html_url': 'https://github.com/one/repo/pull/7#issuecomment-44'}
        if path == '/graphql':
            if 'mutation' in data['query']:
                self.writes.append(data)
                return {'data': {'addDiscussionComment': {'comment': {'databaseId': 44, 'url': 'https://github.com/one/repo/discussions/7#discussioncomment-44'}}}}
            return {'data': {'repository': {'databaseId': 11, 'discussion': {'id': 'D_123', 'number': 7, 'locked': False,
                'comments': {'nodes': [], 'pageInfo': {'hasNextPage': False, 'endCursor': None}}}}}}
        raise AssertionError(path)

    def job(self):
        with self.accounts.db() as db:
            db.row_factory = __import__('state_db').Row
            return dict(db.execute('SELECT * FROM comment_outbox').fetchone())

    def echo(self, body, **values):
        payload = {'action': 'created', 'issue': {'number': 7, 'pull_request': {}},
                   'repository': {'id': 11}, 'comment': {'id': 44, 'body': body, 'html_url': 'url', 'user': {'id': 91}}}
        payload.update(values)
        return payload

    def deletion_case(self,kind='pr'):
        if kind=='discussion':
            with self.service.queue(self.binding).connect() as db:
                db.execute('DELETE FROM links')
                db.execute('INSERT INTO links VALUES(?,?,?)',('github-thread:one/repo:discussion:7','1002','7777'))
        self.link();self.bridge.ingest(self.message);self.bridge.tick()
        self.deleted_inputs=[]
        def call(method,path,data=None):
            if method=='DELETE':self.deleted_inputs.append(path);return None
            value=self.discord_call(method,path,data)
            if method=='GET' and path=='/channels/7777/messages/8000':
                value.update(content=self.message['content'],attachments=self.message['attachments'])
            return value
        self.api.call.side_effect=call
        body=(self.writes[0]['variables']['input']['body'] if kind=='discussion' else self.writes[0]['body'])
        value=self.echo(body,action='deleted')
        if kind=='discussion':value.pop('issue');value['discussion']={'number':7}
        return value

    def test_github_deletion_removes_the_forwarded_discord_input_once(self):
        payload=self.deletion_case()
        self.assertFalse(self.bridge.echo(self.binding,'issue_comment',payload))
        self.bridge.tick();self.bridge.tick()
        self.assertEqual(self.deleted_inputs,['/channels/7777/messages/8000'])
        self.assertEqual(len(self.writes),1)
        self.assertFalse(self.bridge.echo(self.binding,'issue_comment',self.echo(self.writes[0]['body'],action='deleted')))
        self.bridge.tick();self.assertEqual(len(self.deleted_inputs),1)

    def test_deletion_uses_known_remote_identity_even_if_marker_was_removed(self):
        payload=self.deletion_case();payload['comment']['body']='Edited on GitHub, without a marker'
        self.assertFalse(self.bridge.echo(self.binding,'issue_comment',payload));self.bridge.tick()
        self.assertEqual(len(self.deleted_inputs),1)

    def test_deletion_never_removes_a_locally_edited_discord_input(self):
        payload=self.deletion_case();self.message['content']='New Discord-only content'
        self.assertFalse(self.bridge.echo(self.binding,'issue_comment',payload));self.bridge.tick()
        self.assertEqual(self.deleted_inputs,[])

    def test_legacy_deletion_requires_matching_content_and_keeps_body_encrypted(self):
        payload=self.deletion_case()
        with self.accounts.db() as db:db.execute('UPDATE bridge_replies SET input_hash=NULL')
        self.service.github=lambda _:self.github
        self.bridge.echo(self.binding,'issue_comment',payload)
        with self.accounts.db() as db:
            raw=db.execute('SELECT deleted_body FROM bridge_replies').fetchone()[0]
            self.assertNotIn(b'Hello from Discord',bytes(raw))
        self.bridge.tick();self.assertEqual(len(self.deleted_inputs),1)
        with self.accounts.db() as db:self.assertIsNone(db.execute('SELECT deleted_body FROM bridge_replies').fetchone()[0])

    def test_deletion_rejects_other_repository_topic_and_author(self):
        payload=self.deletion_case()
        for change in ({'issue':{'number':8,'pull_request':{}}},{'issue':{'number':7}},
                       {'comment':dict(payload['comment'],user={'id':92})}):
            value=copy.deepcopy(payload);value.update(change)
            self.assertFalse(self.bridge.echo(self.binding,'issue_comment',value))
        self.bridge.tick();self.assertEqual(self.deleted_inputs,[])

    def test_missing_manage_messages_permission_retries_without_reposting(self):
        payload=self.deletion_case();call=self.api.call.side_effect
        failed=[True]
        def deny(method,path,data=None):
            if method=='DELETE' and failed[0]:raise ApiError('Discord',403,50013)
            return call(method,path,data)
        self.api.call.side_effect=deny
        self.bridge.echo(self.binding,'issue_comment',payload);self.bridge.tick()
        self.assertEqual(self.deleted_inputs,[])
        failed[0]=False;self.clock.return_value+=61
        self.bridge.tick()
        self.assertEqual(len(self.deleted_inputs),1);self.assertEqual(len(self.writes),1)

    def test_discussion_deletion_is_durable_across_worker_restart(self):
        payload=self.deletion_case('discussion')
        self.assertFalse(self.bridge.echo(self.binding,'discussion_comment',payload))
        restarted=CommentBridge(self.service,self.accounts,self.clock,lambda service,token:self.github)
        restarted.tick()
        self.assertEqual(self.deleted_inputs,['/channels/7777/messages/8000'])

    def test_other_server_does_not_schedule_deletion_of_the_original_input(self):
        payload=self.deletion_case()
        other=self.service.registry.get(self.service.registry.add('other',11,'one/repo',101,'app',config(2000)))
        self.assertFalse(self.bridge.echo(other,'issue_comment',copy.deepcopy(payload)))
        self.bridge.tick();self.assertEqual(self.deleted_inputs,[])
        self.assertFalse(self.bridge.echo(self.binding,'issue_comment',payload));self.bridge.tick()
        self.assertEqual(len(self.deleted_inputs),1)

    def test_already_deleted_discord_input_finishes_without_retry(self):
        payload=self.deletion_case();call=self.api.call.side_effect
        def missing(method,path,data=None):
            if method=='GET' and path=='/channels/7777/messages/8000':raise ApiError('Discord',404,10008)
            return call(method,path,data)
        self.api.call.side_effect=missing
        self.bridge.echo(self.binding,'issue_comment',payload);self.bridge.tick()
        with self.accounts.db() as db:
            row=db.execute('SELECT cleaned,deleted_body FROM bridge_replies').fetchone()
        self.assertEqual(row,(1,None))

    def test_tokens_and_pending_bodies_are_encrypted_in_the_backed_up_database(self):
        self.link()
        self.bridge.ingest(self.message)
        with self.accounts.db() as db:
            token = db.execute('SELECT credential FROM personal_accounts').fetchone()[0]
            body = db.execute('SELECT payload FROM comment_outbox').fetchone()[0]
        self.assertNotIn(b'access-secret', token)
        self.assertNotIn(b'refresh-secret', token)
        self.assertNotIn(b'Hello from Discord', body)
        self.assertEqual(self.accounts.decode(token)['access_token'], 'access-secret')
        self.assertEqual(self.accounts.decode(body)['content'], 'Hello from Discord')

    def test_guild_consent_is_separate_and_mentions_only_discards_credentials(self):
        self.link(comments=False)
        self.assertFalse(self.accounts.get('55', '1000')['authorized'])
        self.assertFalse(self.accounts.get('55', '2000')['mentions'])
        self.assertFalse(self.bridge.ingest(self.message))
        self.link()
        self.link(guild='2000', comments=False)
        self.assertTrue(self.accounts.get('55', '1000')['comments'])
        self.assertFalse(self.accounts.get('55', '2000')['comments'])
        self.assertTrue(self.accounts.get('55', '1000')['authorized'])

    def test_cannot_bind_someone_elses_github_or_silently_replace_identity(self):
        self.link()
        with self.assertRaises(ConnectError):
            self.link(discord='56')
        with self.assertRaises(ConnectError):
            self.link(profile={'id': 92, 'login': 'bob'})
        self.assertEqual(self.accounts.get('55')['github'], '91')

    def test_disconnect_removes_tokens_and_cancels_pending_comments(self):
        self.link()
        self.bridge.ingest(self.message)
        self.accounts.disconnect(discord='55')
        self.assertIsNone(self.accounts.get('55'))
        self.assertEqual(self.job()['state'], 'failed')
        self.assertIsNone(self.job()['payload'])
        self.assertFalse(self.bridge.tick())
        self.assertFalse(self.writes)

    def test_refresh_rotates_once_and_removes_old_refresh_token_before_exchange(self):
        self.link()
        generation = self.accounts.get('55')['generation']
        self.clock.return_value = 30000
        refreshed = dict(self.credential, access_token='next-access', refresh_token='next-refresh')
        def exchange(*args, **kwargs):
            with self.accounts.db() as db:
                self.assertIsNone(db.execute('SELECT credential FROM personal_accounts').fetchone()[0])
            return refreshed
        with patch('account_links.UserApis.request', side_effect=exchange) as request:
            with self.accounts.lock:
                self.assertEqual(self.accounts.token('55', generation), 'next-access')
                self.assertEqual(self.accounts.token('55', generation), 'next-access')
            self.assertEqual(request.call_count, 1)
        with self.accounts.db() as db:
            raw = db.execute('SELECT credential FROM personal_accounts').fetchone()[0]
        self.assertEqual(self.accounts.decode(raw)['refresh_token'], 'next-refresh')

    def test_refresh_failure_requires_reconnect_without_reusing_refresh_token(self):
        self.link()
        generation = self.accounts.get('55')['generation']
        self.clock.return_value = 30000
        with patch('account_links.UserApis.request', side_effect=ConnectError('expired', 403)) as request:
            for _ in range(2):
                with self.assertRaises(ConnectError):
                    self.accounts.token('55', generation)
            self.assertEqual(request.call_count, 1)

    def test_normal_members_can_use_account_commands_and_replies_are_private(self):
        payload = {'id': '9999', 'guild_id': '1000', 'channel_id': '1002', 'member': {'permissions': '0', 'user': {'id': '55'}},
                   'data': {'name': 'account', 'options': [{'name': 'connect'}]}}
        status, response = self.accounts.interaction(payload, self.sessions, DiscordConnect.message)
        self.assertEqual(status, 200)
        self.assertEqual(response['data']['flags'], 64)
        url = response['data']['components'][0]['components'][0]['url']
        code = parse_qs(urlsplit(url).query)['ticket'][0]
        with self.assertRaises(ValueError):
            self.sessions.consume_ticket(code)
        self.assertEqual(self.sessions.consume_ticket(code, purpose='account')['user'], '55')
        self.assertIsNone(command_definition()['default_member_permissions'])

    def test_only_opted_in_human_messages_in_a_known_thread_are_enqueued(self):
        self.link()
        for updates in ({'webhook_id': '99'}, {'author': {'bot': True}}, {'type': 21},
                        {'channel_id': '1002'}, {'guild_id': '2000'}, {'author_id': '56'}, {'content': ''}):
            with self.subTest(updates=updates):
                self.assertFalse(self.bridge.ingest(dict(self.message, **updates)))
        self.assertTrue(self.bridge.ingest(self.message))
        self.assertFalse(self.bridge.ingest(self.message))

    def test_comment_write_uses_user_identity_and_success_feedback_is_not_another_comment(self):
        self.link()
        self.bridge.ingest(self.message)
        self.assertTrue(self.bridge.tick())
        self.assertEqual(len(self.writes), 1)
        self.assertIn('Hello from Discord\n<!-- threadle-comment:', self.writes[0]['body'])
        self.assertEqual(self.job()['state'], 'done')
        self.assertIsNone(self.job()['payload'])
        self.assertFalse(self.bridge.tick())
        self.assertEqual(len(self.writes), 1)
        self.assertTrue(any(call.args[0] == 'PUT' for call in self.api.call.call_args_list))

    def test_unlinked_users_cannot_trigger_installation_token_fallback(self):
        self.assertFalse(self.bridge.ingest(self.message))
        self.github.call.assert_not_called()
        self.link()
        self.bridge.ingest(self.message)
        self.accounts.disconnect(discord='55')
        self.bridge.tick()
        self.assertFalse(self.writes)

    def test_changed_discord_access_fails_closed_before_github_write(self):
        self.link()
        self.bridge.ingest(self.message)
        original = self.discord_call
        self.api.call.side_effect = lambda method, path, data=None: ({'id': '7777', 'type': 11, 'guild_id': '2000', 'parent_id': '1002'} if path == '/channels/7777' else original(method, path, data))
        self.bridge.tick()
        self.assertEqual(self.job()['state'], 'failed')
        self.assertFalse(self.writes)

    def test_deleted_discord_message_and_missing_repository_access_do_not_post(self):
        self.link()
        self.bridge.ingest(self.message)
        self.github.call.side_effect = ApiError('GitHub', 404)
        self.bridge.tick()
        self.assertEqual(self.job()['state'], 'failed')
        self.assertFalse(self.writes)

    def test_early_webhook_matches_persisted_sending_intent_for_origin_card(self):
        self.link()
        self.bridge.ingest(self.message)
        original = self.github_call
        def call(method, path, data=None):
            if method == 'POST' and path.endswith('/comments'):
                self.assertEqual(self.job()['state'], 'sending')
                payload = self.echo(data['body'])
                self.assertFalse(self.bridge.echo(self.binding, 'issue_comment', payload))
                self.assertEqual(payload['_bridge_comment_operation'], self.job()['operation'])
            return original(method, path, data)
        self.github.call.side_effect = call
        self.bridge.tick()
        self.assertEqual(self.job()['state'], 'done')
        self.assertFalse(self.bridge.echo(self.binding, 'issue_comment', self.echo(self.writes[0]['body'])))

    def test_echo_does_not_hide_unrelated_comments_or_other_server_notifications(self):
        self.link()
        self.bridge.ingest(self.message)
        self.bridge.tick()
        body = self.writes[0]['body']
        other = self.service.registry.get(self.service.registry.add('other', 11, 'one/repo', 101, 'app', config(2000)))
        payload = self.echo(body)
        self.assertFalse(self.bridge.echo(other, 'issue_comment', payload))
        self.assertNotIn('threadle-comment:', payload['comment']['body'])
        self.assertNotIn('_bridge_comment_operation', payload)
        for payload in (self.echo(body.replace('threadle-comment:', 'threadle-comment:f')), self.echo(body, issue={'number': 8}),
                        self.echo(body, comment={'id': 44, 'user': {'id': 92}, 'body': body}),
                        self.echo(body, comment={'id': 45, 'user': {'id': 91}, 'body': body}),
                        self.echo(body, action='edited')):
            self.assertFalse(self.bridge.echo(self.binding, 'issue_comment', payload))

    def test_late_echo_after_disconnect_does_not_duplicate_or_reauthorize_the_account(self):
        self.link()
        self.bridge.ingest(self.message)
        original = self.github_call
        def call(method, path, data=None):
            if method == 'POST' and path.endswith('/comments'):
                self.writes.append(data)
                raise ApiError('GitHub', 'network')
            return original(method, path, data)
        self.github.call.side_effect = call
        self.bridge.tick()
        self.accounts.disconnect(discord='55')
        self.assertEqual(self.job()['state'], 'failed')
        self.assertTrue(self.bridge.echo(self.binding, 'issue_comment', self.echo(self.writes[0]['body'])))
        self.assertEqual(self.job()['state'], 'done')
        self.assertIsNone(self.accounts.get('55'))

    def test_ambiguous_write_recovers_receipt_without_posting_again(self):
        self.link()
        self.bridge.ingest(self.message)
        original = self.github_call
        def call(method, path, data=None):
            if method == 'POST' and path.endswith('/comments'):
                self.writes.append(data)
                self.comments = [{'id': 44, 'html_url': 'url', 'body': data['body'], 'user': {'id': 91}}]
                raise ApiError('GitHub', 'network')
            return original(method, path, data)
        self.github.call.side_effect = call
        self.bridge.tick()
        self.assertEqual(self.job()['state'], 'uncertain')
        self.clock.return_value += 20
        restarted = CommentBridge(self.service, self.accounts, self.clock, lambda service, token: self.github)
        restarted.tick()
        self.assertEqual(self.job()['state'], 'done')
        self.assertEqual(len(self.writes), 1)

    def test_missing_ambiguous_receipt_never_blindly_reposts(self):
        self.link()
        self.bridge.ingest(self.message)
        original = self.github_call
        def call(method, path, data=None):
            if method == 'POST' and path.endswith('/comments'):
                self.writes.append(data)
                raise ApiError('GitHub', 'network')
            return original(method, path, data)
        self.github.call.side_effect = call
        for _ in range(8):
            self.bridge.tick()
            self.clock.return_value += 400
        self.assertEqual(self.job()['state'], 'failed')
        self.assertEqual(self.job()['error'], 'delivery-uncertain')
        self.assertEqual(len(self.writes), 1)

    def test_rate_limited_reconciliation_keeps_ambiguous_state_and_obeys_retry_after(self):
        self.link()
        self.bridge.ingest(self.message)
        original = self.github_call
        def call(method, path, data=None):
            if method == 'POST' and path.endswith('/comments'):
                self.writes.append(data)
                raise ApiError('GitHub', 'network')
            if '/comments?' in path and self.writes:
                raise ApiError('GitHub', 429, retry_after=3600)
            return original(method, path, data)
        self.github.call.side_effect = call
        self.bridge.tick()
        self.clock.return_value += 20
        self.bridge.tick()
        self.assertEqual(self.job()['state'], 'uncertain')
        self.assertGreaterEqual(self.job()['next'], self.clock() + 3600)
        self.clock.return_value += 4000
        self.bridge.tick()
        self.assertEqual(len(self.writes), 1)

    def test_restored_presend_backup_reconciles_before_writing(self):
        self.link()
        self.bridge.ingest(self.message)
        self.comments = [{'id': 44, 'html_url': 'url', 'body': 'old text' + self.bridge.marker(self.job()['operation']), 'user': {'id': 91}}]
        self.bridge.tick()
        self.assertEqual(self.job()['state'], 'done')
        self.assertFalse(self.writes)

    def test_discussion_comments_use_user_graphql_mutation_and_are_individually_scoped(self):
        self.link()
        with self.service.queue(self.binding).connect() as db:
            db.execute('DELETE FROM links')
            db.execute('INSERT INTO links VALUES(?,?,?)', ('github-thread:one/repo:discussion:7', '1002', '7777'))
        self.bridge.ingest(self.message)
        self.bridge.tick()
        self.assertEqual(self.job()['state'], 'done')
        self.assertEqual(self.writes[0]['variables']['input']['discussionId'], 'D_123')
        self.assertIn('Hello from Discord', self.writes[0]['variables']['input']['body'])

    def test_attachment_links_are_bounded_and_never_fetch_arbitrary_urls(self):
        self.link()
        self.assertFalse(self.bridge.ingest(dict(self.message, attachments=[{'url': 'http://127.0.0.1/private'}])))
        message = dict(self.message, content='', attachments=[{'url': 'https://cdn.discordapp.com/attachments/1/2/image.png', 'filename': 'screenshot.png'}])
        self.assertTrue(self.bridge.ingest(message))
        self.bridge.tick()
        self.assertIn('![screenshot.png](<https://cdn.discordapp.com/', self.writes[0]['body'])

    def test_revocation_requires_a_verified_webhook_and_cancels_pending_writes(self):
        self.link()
        self.bridge.ingest(self.message)
        body = json.dumps({'action': 'revoked', 'sender': {'id': 91}}).encode()
        signature = 'sha256=' + hmac.new(b'app', body, hashlib.sha256).hexdigest()
        self.assertEqual(self.service.receive('/github/app-webhook', 'bad', 'github_app_authorization', 'a' * 32, body), 403)
        self.assertTrue(self.accounts.get('55'))
        self.assertEqual(self.service.receive('/github/app-webhook', signature, 'github_app_authorization', 'a' * 32, body), 200)
        self.assertIsNone(self.accounts.get('55'))
        self.assertEqual(self.job()['state'], 'failed')

    def test_missed_global_revocation_is_recovered_without_an_installation_or_repository_id(self):
        from webhook_recovery import WebhookRecovery
        self.link()
        guid = 'a' * 32
        delivery = {'id': 10, 'guid': guid, 'delivered_at': '2026-11-05T00:00:00Z', 'status_code': 0,
                    'installation_id': None, 'repository_id': None, 'event': 'github_app_authorization'}
        api = Mock(last_link='')
        api.call.return_value = [delivery]
        self.service.tokens = SimpleNamespace(app_api=lambda: api)
        recovery = WebhookRecovery(self.service, clock=lambda: 1793836860.)
        self.assertEqual(recovery.check(), 1)
        api.call.assert_any_call('POST', '/app/hook/deliveries/10/attempts')
        body = json.dumps({'action': 'revoked', 'sender': {'id': 91}}).encode()
        signature = 'sha256=' + hmac.new(b'app', body, hashlib.sha256).hexdigest()
        self.assertEqual(self.service.receive('/github/app-webhook', signature, 'github_app_authorization', guid, body), 200)
        recovery.clock = lambda: 1793840860.
        self.assertEqual(recovery.check(), 0)
        self.assertIsNone(self.accounts.get('55'))

    def test_invalid_user_token_clears_credentials_and_other_pending_comments(self):
        self.link()
        self.bridge.ingest(self.message)
        self.bridge.ingest(dict(self.message, id='8001'))
        self.github.call.side_effect = ApiError('GitHub', 401)
        self.bridge.tick()
        self.assertIsNone(self.accounts.get('55'))
        with self.accounts.db() as db:
            self.assertEqual(db.execute("SELECT count(*) FROM comment_outbox WHERE state IN ('queued','sending','uncertain')").fetchone()[0], 0)
        self.assertFalse(self.writes)

    def test_gateway_intent_is_detected_without_breaking_notification_clients(self):
        self.assertTrue(self.bridge.discover_intent())
        self.api.call.side_effect = ApiError('Discord', 403)
        self.assertFalse(self.bridge.discover_intent())

    def test_user_write_transport_never_retries_a_post_after_network_failure(self):
        from urllib.error import URLError
        with patch('comment_bridge.urlopen', side_effect=URLError('timeout')) as request:
            with self.assertRaises(ApiError):
                UserApi(self.service, 'user-token').call('POST', '/repos/one/repo/issues/7/comments', {'body': 'hello'})
            self.assertEqual(request.call_count, 1)

    @unittest.skipUnless(__import__('os').name == 'nt', 'Windows production key protection')
    def test_accounts_and_pending_comments_survive_encrypted_migration_and_managed_backup(self):
        from state_encryption import migrate, finalize
        from state_backups import create, verify
        self.link()
        self.bridge.ingest(self.message)
        conversion = self.root / 'cd-deployments' / 'account-encryption'
        migrate(self.root, conversion)
        finalize(self.root, conversion)
        self.assertFalse(self.service.registry.path.read_bytes().startswith(b'SQLite format 3'))
        snapshot = create(self.root)
        self.assertTrue(verify(snapshot)['encrypted'])
        self.assertTrue(self.accounts.get('55', '1000')['comments'])
        self.assertTrue(self.bridge.tick())
        self.assertEqual(self.job()['state'], 'done')
        self.assertEqual(len(self.writes), 1)

    def policy(self, body='Hi @alice'):
        self.service.tokens = SimpleNamespace(token=lambda *args: 'installation')
        self.service.api_factory = lambda *args: self.github
        return MentionPolicy(self.service, self.accounts, self.binding, 'issue_comment', {'comment': {'body': body}}, 'delivery-1')

    def test_mentions_exclude_code_email_urls_and_team_references(self):
        self.assertEqual(names('Hi @alice `@bob` ```py\n@chris\n``` https://host/@dave mail@eve.com @org/team'), {'alice'})
        self.assertEqual(replace('@alice `@alice`', {'alice': '55'}), '<@55> `@alice`')

    def test_linked_mentions_stay_inside_cards_without_external_pings(self):
        self.link()
        policy = self.policy()
        data = {'embeds': [{'description': 'Hi @alice and @everyone'}], 'allowed_mentions': {'parse': []}}
        value, receipt = policy.prepare('POST', '/channels/7777/messages', data)
        self.assertNotIn('content', value)
        self.assertIn('<@55>', value['embeds'][0]['description'])
        self.assertEqual(value['allowed_mentions'], {'parse': [], 'users': [], 'replied_user': False})
        self.assertIn('@everyone', value['embeds'][0]['description'])
        policy.remember(receipt)
        value, _ = policy.prepare('POST', '/channels/7777/messages', data)
        self.assertFalse(value['allowed_mentions']['users'])
        self.assertNotIn('content', value)
        self.assertEqual(data['embeds'][0]['description'], 'Hi @alice and @everyone')
        with self.accounts.db() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM mention_receipts').fetchone()[0],0)


    def test_thread_ping_defaults_to_the_server_mention_preference_and_only_sends_once(self):
        from thread_card_v2 import render
        self.link()
        policy = self.policy()
        data = {'embeds': [{'description': 'Hi @alice and @everyone'}], '_mention_names': ['alice']}
        path = '/channels/7777/messages'
        self.assertTrue(self.accounts.get('55', '1000')['mention_pings'])
        self.assertFalse(self.accounts.get('55', '1001')['mention_pings'])
        value, receipt = policy.prepare('POST', path, data)
        self.assertIsNotNone(receipt)
        payload = {'id': '660', 'guild_id': '1000', 'channel_id': '7777',
                   'member': {'user': {'id': '55'}}, 'data': {'options': [{'name': 'mentions-off'}]}}
        self.assertEqual(value['allowed_mentions']['users'], ['55'])
        wire = render({key: val for key, val in value.items() if not key.startswith('_')})
        self.assertNotIn('embeds', wire)
        self.assertEqual(wire['components'][0]['components'][0]['content'], 'Hi <@55> and @everyone')
        for method, destination, variant in (
            ('POST', path, {'flags': 4096}),
            ('POST', path, {'_mention_names': []}),
            ('PATCH', path + '/23', {}),
        ):
            silent, operation = policy.prepare(method, destination, dict(data, **variant))
            self.assertEqual(silent['allowed_mentions']['users'], [])
            self.assertIsNone(operation)
        from notification_layout import message_pages
        repeated = {'description': ('@alice ' * 500).strip()}
        pages = message_pages(repeated, component_limits=True)
        self.assertGreater(len(pages), 1)
        for page in pages:
            value, _ = policy.prepare('POST', path, dict(data, embeds=page))
            self.assertIsNotNone(render(value))
            self.assertEqual(value['embeds'][0]['description'].count('<@55>'), 1)
        policy.remember(receipt)
        _, receipt = self.policy().prepare('POST', path, data)
        self.assertIsNone(receipt)
        self.accounts.interaction(payload, self.sessions, Mock())
        self.link(guild='1001')
        self.link()
        self.assertFalse(self.accounts.get('55', '1000')['mention_pings'])
        self.assertTrue(self.accounts.get('55', '1001')['mention_pings'])
        silent_policy = self.policy()
        silent_policy.event_id = 'delivery-after-opt-out'
        silent, receipt = silent_policy.prepare('POST', path, data)
        self.assertIsNone(receipt)
        self.assertEqual(silent['allowed_mentions']['users'], [])
        self.assertIn('<@55>', silent['embeds'][0]['description'])
        self.link(guild='1001', mentions=False)
        self.assertFalse(self.accounts.get('55', '1001')['mention_pings'])
        payload['data']['options'][0]['name'] = 'mentions-on'
        self.accounts.interaction(payload, self.sessions, Mock())
        self.link(mentions=False)
        self.assertTrue(self.accounts.get('55', '1000')['mention_pings'])
        self.assertIsNotNone(silent_policy.prepare('POST', path, data)[1])
        self.accounts.disconnect(discord='55')
        self.link(mentions=False)
        self.assertFalse(self.accounts.get('55', '1000')['mention_pings'])

    def test_card_mentions_preserve_normal_content_and_field_names(self):
        self.link()
        data={'content':'Threadle update','embeds':[{'fields':[{'name':'Review','value':'Ask @alice'}]}]}
        value,_=self.policy().prepare('POST','/channels/7777/messages',data)
        self.assertEqual(value['content'],'Threadle update')
        self.assertEqual(value['embeds'][0]['fields'][0],{'name':'Review','value':'Ask <@55>'})
        self.assertEqual(value['allowed_mentions']['users'],[])

    def test_silent_messages_and_edits_render_mentions_without_notifying(self):
        self.link()
        policy = self.policy()
        for method, path, flags in (('POST', '/channels/7777/messages', 4096), ('PATCH', '/channels/7777/messages/88', 0)):
            value, _ = policy.prepare(method, path, {'embeds': [{'description': '@alice'}], 'flags': flags})
            self.assertIn('<@55>', value['embeds'][0]['description'])
            self.assertFalse(value['allowed_mentions']['users'])
            self.assertNotIn('content', value)

    def test_temporary_discord_lookup_errors_only_retry_unsent_pings(self):
        self.link()
        path = '/channels/7777/messages'
        data = {'embeds': [{'description': '@alice'}], '_mention_names': ['alice']}
        for status, retry_after in ((429, 30), (403, 30), (503, None), ('network', None)):
            with self.subTest(status=status):
                policy = self.policy()
                failure = ApiError('Discord', status, retry_after=retry_after)
                self.api.call.side_effect = failure
                quiet = dict(data, flags=1 << 12)
                self.assertEqual(policy.prepare('POST', path, quiet), (quiet, None))
                with self.assertRaises(ApiError) as retry:
                    policy.prepare('POST', path, data)
                self.assertIs(retry.exception, failure)
        policy.remember(('7777', {'55'}))
        self.assertEqual(policy.prepare('POST', path, data), (data, None))


    def mention_transport(self):
        import io
        from delivery import CachedThreads
        from discord_threads import Api, Topic

        self.link()
        self.link(discord='56', profile={'id': 92, 'login': 'bob'})
        self.link(discord='57', profile={'id': 93, 'login': 'carol'})
        self.github.call.side_effect = lambda method, path, *args: {
            '/users/alice': self.profile, '/users/bob': {'id': 92, 'login': 'bob'},
            '/users/carol': {'id': 93, 'login': 'carol'},
        }[path]
        transport = Api('Discord', 'https://discord.invalid', 'fake-token', 'Bot')
        threads = CachedThreads(transport, '1000', {'pr': '1002'}, self.service.queue(self.binding))
        threads.ensure = Mock(return_value={'id': '7777'})
        threads.bot = {'id': '99'}
        transport.message_tracking.set_owner('99')
        topic = Topic('one/repo', 'pr', 7, 'PR title', 'https://github.com/one/repo/pull/7')
        messages = {}
        writes = []

        def respond(request, timeout):
            path = urlsplit(request.full_url).path
            parent = '/channels/7777/messages'
            if request.method == 'POST' and path == parent:
                wire = json.loads(request.data)
                identity = str(9000 + len(writes))
                messages[identity] = dict(wire, id=identity, author=threads.bot)
                writes.append(('POST', identity, wire))
                result = messages[identity]
            elif path.startswith(parent + '/'):
                identity = path.rsplit('/', 1)[-1]
                if request.method == 'PATCH':
                    wire = json.loads(request.data)
                    messages[identity].update(wire)
                    writes.append(('PATCH', identity, wire))
                if request.method == 'DELETE':
                    writes.append(('DELETE', identity, None))
                    del messages[identity]
                    result = None
                else:
                    result = messages[identity]
            elif request.method == 'GET' and path == parent:
                result = list(reversed(messages.values()))
            else:
                raise AssertionError((request.method, path))
            response = io.BytesIO(json.dumps(result).encode())
            response.headers = {}
            return response

        return transport, threads, topic, messages, writes, respond

    def assert_mention_card(self, message, title, source, mention):
        from thread_card_v2 import restore

        card, = restore(message)['embeds']
        self.assertEqual(card['title'], title)
        self.assertEqual(card['url'], source)
        self.assertEqual(card['description'], mention)

    def test_edited_pr_comment_pings_only_new_people_in_its_existing_thread(self):
        from message_edits import deliver_events
        from thread_card_v2 import V2, restore

        transport, threads, topic, messages, writes, respond = self.mention_transport()

        def deliver(identity, body, earlier=None, minute=0):
            payload = {'action': 'created' if earlier is None else 'edited',
                       'comment': {'id': 7, 'body': body, 'html_url': topic.url + '#issuecomment-7',
                                   'updated_at': f'2026-11-27T00:{minute:02d}:00Z'}}
            if earlier is not None:
                payload['changes'] = {'body': {'from': earlier}}
            transport.mention_policy = self.policy(body)
            transport.mention_policy.event_id = identity
            self.assertEqual(deliver_events(threads, topic, 'issue_comment', payload, identity, lambda: False, 'en'),
                             '7777')

        original = 'Please check @bob.'
        edited = 'Please check @bob and @alice.'

        def unavailable_roles(method, path, data=None):
            if method == 'GET' and path == '/guilds/1000/roles':
                raise ApiError('Discord', 429, retry_after=30)
            return self.discord_call(method, path, data)

        with patch('discord_threads.urlopen', side_effect=respond):
            deliver('created', original)
            self.api.call.side_effect = unavailable_roles
            try:
                with self.assertRaises(ApiError) as failure:
                    deliver('edit-1', edited, original, 1)
            finally:
                self.api.call.side_effect = self.discord_call
            self.assertEqual(failure.exception.retry_after, 30)
            self.assertEqual([method for method, _, _ in writes], ['POST', 'PATCH'])
            deliver('edit-1', edited, original, 1)
            self.assertEqual([method for method, _, _ in writes], ['POST', 'PATCH', 'POST'])
            deliver('edit-1', edited, original, 1)
            deliver('edit-2', edited + ' Thanks!', edited, 2)
            threads.silent_notifications = True
            deliver('edit-3', edited + ' Thanks! @carol', edited + ' Thanks!', 3)
        posts = [row for method, _, row in writes if method == 'POST']
        self.assertEqual([row['allowed_mentions']['users'] for row in posts], [['56'], ['55']])
        self.assertTrue(posts[0]['flags'] & V2)
        self.assert_mention_card(posts[1], 'New mention on GitHub',
                                 'https://discord.com/channels/1000/7777/9000', '<@55>')
        self.assertTrue(all(not wire['allowed_mentions'].get('users') for method, _, wire in writes if method == 'PATCH'))
        self.assertIn('<@57>', restore(messages['9000'])['embeds'][0]['description'])

    def test_review_reply_and_edit_alerts_link_to_the_same_conversation_card(self):
        from message_edits import deliver_events
        from test_review_conversations import comment, conversation, response
        from thread_card_v2 import restore

        transport, threads, topic, messages, writes, respond = self.mention_transport()
        user_lookup = self.github.call.side_effect
        original = 'Updated the test fixture, @bob.'
        edited = 'Updated the test fixture, @bob and @alice.'
        root = dict(comment(1), url=topic.url + '#discussion_r1')
        reply = dict(comment(2, original), url=topic.url + '#discussion_r2')
        snapshot = [conversation(comments=[root])]

        def github_call(method, path, *args):
            if path == '/graphql':
                return response(snapshot)
            return user_lookup(method, path, *args)

        self.github.call.side_effect = github_call

        def deliver(identity, value, action='created', earlier=None):
            payload = {'action': action, 'comment': {
                'id': value['databaseId'], 'node_id': value['id'], 'body': value['body'],
                'html_url': value['url'], 'updated_at': value['updatedAt'],
                'in_reply_to_id': (value.get('replyTo') or {}).get('databaseId'),
            }}
            if earlier is not None:
                payload['changes'] = {'body': {'from': earlier}}
            transport.mention_policy = self.policy(value['body'])
            transport.mention_policy.event_id = identity
            deliver_events(threads, topic, 'pull_request_review_comment', payload, identity,
                           lambda: False, 'en', github=self.github)

        def card_at(*, source=None, title=None):
            return next((identity, embed) for identity, row in messages.items()
                        for embed in restore(row).get('embeds', [])
                        if (source and embed.get('url') == source) or (title and embed.get('title') == title))

        with patch('discord_threads.urlopen', side_effect=respond):
            deliver('review-root', root)
            original_group, _ = card_at(source=root['url'])
            jump = f'https://discord.com/channels/1000/7777/{original_group}'
            snapshot[0]['comments']['nodes'].append(reply)
            deliver('review-reply', reply)
            reply_id, alert = card_at(title='New code review reply')
            self.assertEqual(alert['url'], jump)
            self.assertEqual(alert['description'], '<@56>')
            group_id, group = card_at(source=root['url'])
            self.assertEqual(group_id, original_group)
            self.assertIn('Updated the test fixture', group['description'])
            self.assertNotIn('View reply', group['description'])
            deliver('review-reply', reply)

            reply.update(body=edited, updatedAt='2026-11-05T01:00:00Z')
            deliver('review-edit', reply, 'edited', original)
            deliver('review-edit', reply, 'edited', original)
            edited_id, edited_body = card_at(title='New code review reply')
            self.assertEqual(edited_id, reply_id)
            self.assertIn('<@55>', edited_body['description'])
            notifying_posts = [(message, wire) for method, message, wire in writes
                               if method == 'POST' and wire['allowed_mentions'].get('users')]
            self.assertEqual([wire['allowed_mentions']['users'] for _, wire in notifying_posts],
                             [['56'], ['55']])
            self.assertEqual(notifying_posts[0][0], reply_id)
            self.assert_mention_card(notifying_posts[1][1], 'New mention on GitHub', jump, '<@55>')
            self.assertTrue(all(not wire['allowed_mentions'].get('users')
                                for method, _, wire in writes if method == 'PATCH'))

            reply.update(body=edited + ' Recovered change for @carol.', updatedAt='2026-11-05T01:01:00Z')
            sibling = dict(comment(3, 'Another reply.'), url=topic.url + '#discussion_r3')
            snapshot[0]['comments']['nodes'].append(sibling)
            sent_before = sum(method == 'POST' for method, _, _ in writes)
            deliver('review-sibling', sibling)
            recovered_id, recovered_alert = card_at(title='New code review reply')
            self.assertEqual(recovered_id, reply_id)
            self.assertEqual(recovered_alert['url'], jump)
            self.assertIn('Recovered change', card_at(source=root['url'])[1]['description'])
            self.assertEqual(sum(method == 'POST' for method, _, _ in writes), sent_before)

            snapshot[0]['comments']['nodes'].remove(reply)
            deliver('review-delete', reply, 'deleted')
            self.assertNotIn(reply_id, messages)
            self.assertNotIn('Updated the test fixture', card_at(source=root['url'])[1]['description'])

    def test_scheduled_notifications_cannot_inherit_another_threads_mention_policy(self):
        import threading
        from discord_threads import Api
        api = Api('Discord', 'https://discord.com/api/v10', 'bot', 'Bot')
        policy = object()
        api.mention_policy = policy
        observed = []
        def scheduled():
            observed.append(api.mention_policy)
            api.mention_policy = None
        worker = threading.Thread(target=scheduled)
        worker.start()
        worker.join(timeout=2)
        self.assertEqual(observed, [None])
        self.assertIs(api.mention_policy, policy)

    def test_nonmember_hidden_channel_and_recycled_login_never_ping(self):
        self.link()
        data = {'embeds': [{'description': '@alice'}], '_mention_names': ['alice']}
        for status in (403, 404):
            with self.subTest(status=status):
                self.api.call.side_effect = ApiError('Discord', status)
                self.assertEqual(self.policy().prepare('POST', '/channels/7777/messages', data), (data, None))
        self.api.call.side_effect = self.discord_call
        self.profile = {'id': 99, 'login': 'alice'}
        self.assertEqual(self.policy().prepare('POST', '/channels/7777/messages', data)[0], data)

    def test_github_renames_resolve_by_numeric_identity_and_legacy_delivery_is_unchanged(self):
        from dataclasses import replace as binding_replace
        self.link()
        self.profile = {'id': 91, 'login': 'new-login'}
        original = self.github_call
        self.github.call.side_effect = lambda method, path, data=None: self.profile if path == '/users/new-login' else original(method, path, data)
        policy = self.policy('Hi @new-login')
        data = {'embeds': [{'description': '@new-login'}]}
        value, _ = policy.prepare('POST', '/channels/7777/messages', data)
        self.assertNotIn('content', value)
        self.assertIn('<@55>',value['embeds'][0]['description'])
        self.assertEqual(self.accounts.get('55')['login'], 'new-login')
        policy.binding = binding_replace(self.binding, auth='legacy')
        self.assertEqual(policy.prepare('POST', '/channels/7777/messages', data)[0], data)

class AccountWebTests(unittest.TestCase):
    setUp = AccountTests.setUp
    discord_call = AccountTests.discord_call
    github_call = AccountTests.github_call
    def web(self, discord='55'):
        web = SimpleNamespace(sessions=self.sessions, settings=self.settings, service=self.service,
                              users=Mock(), redirect=Mock(), send=Mock())
        web.users.exchange.return_value = self.credential
        web.users.discord.return_value = {'id': discord}
        web.users.github.return_value = self.profile
        web.users.guilds.return_value = [{'id': '1000'}]
        return web, AccountWeb(web)

    def pending(self):
        return self.sessions.create({'account_pending': {'user': '55', 'guild': '1000', 'channel': '1002', 'expires': time.time() + 300}})

    def test_account_oauth_verifies_same_discord_identity_before_github_authorization(self):
        web, flow = self.web(discord='56')
        session = self.pending()
        state, _ = self.sessions.state(session, 'account:discord')
        with self.assertRaises(ConnectError):
            flow.callback(None, 'discord', session, {'state': state, 'code': 'code'})
        self.assertIsNone(self.accounts.get('55'))

    def test_github_state_cannot_be_used_before_explicit_consent(self):
        web, flow = self.web()
        session = self.pending()
        state, _ = self.sessions.state(session, 'account:github')
        with self.assertRaises(ConnectError):
            flow.callback(None, 'github', session, {'state': state, 'code': 'code'})
        web.users.exchange.assert_not_called()

    def test_complete_oauth_uses_pkce_expiring_tokens_and_keeps_no_session_credentials(self):
        web, flow = self.web()
        session = self.pending()
        session.data['account_discord_verified'] = True
        self.sessions.save(session)
        flow.post(None, '/connect/account/github', session, {'mentions': '1', 'comments': '1', 'terms': '1', 'age': '1'})
        url = web.redirect.call_args.args[1]
        query = parse_qs(urlsplit(url).query)
        self.assertEqual(query['code_challenge_method'], ['S256'])
        self.assertEqual(query['scope'], ['offline_access'])
        flow.callback(None, 'github', session, {'state': query['state'][0], 'code': 'code'})
        self.assertTrue(self.accounts.get('55', '1000')['comments'])
        self.assertIsNone(self.sessions.get(session.key))
        with self.assertRaises(ConnectError):
            flow.callback(None, 'github', session, {'state': query['state'][0], 'code': 'code'})

    def test_account_ticket_cannot_be_reused_for_repository_setup(self):
        web, flow = self.web()
        code = self.sessions.ticket('account:123', '55', '1000', '1002')
        flow.get(None, None, {'ticket': code})
        with self.assertRaises(ConnectError):
            flow.get(None, None, {'ticket': code})

    def test_http_account_page_is_private_and_checks_csrf_before_oauth(self):
        import http.client
        import threading
        from http.server import ThreadingHTTPServer
        from service import handler
        from connect_web import Onboarding, COOKIE
        from urllib.parse import urlencode
        web, _ = self.web()
        self.service.web = Onboarding(self.service, self.settings, users=web.users, sessions=self.sessions)
        server = ThreadingHTTPServer(('127.0.0.1', 0), handler(self.service))
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        session = self.pending()
        session.data['account_discord_verified'] = True
        self.sessions.save(session)
        connection = http.client.HTTPConnection('127.0.0.1', server.server_port, timeout=5)
        self.addCleanup(connection.close)
        headers = {'Host': 'notify.example', 'Cookie': COOKIE + '=' + session.key}
        connection.request('GET', '/connect/account', headers=headers)
        response = connection.getresponse()
        body = response.read().decode()
        self.assertEqual(response.status, 200)
        self.assertIn('noindex,nofollow', body)
        self.assertIn('no-store', response.getheader('Cache-Control'))
        self.assertIn('name="comments"', body)
        self.assertIn('href="/connect/account?lang=en"', body)
        self.assertNotIn('access-secret', body)
        headers.update({'Origin': self.settings.base, 'Content-Type': 'application/x-www-form-urlencoded'})
        connection.request('POST', '/connect/account/github', urlencode({'csrf': 'wrong', 'comments': '1', 'terms': '1', 'age': '1'}), headers)
        response = connection.getresponse()
        response.read()
        self.assertEqual(response.status, 403)
        connection.request('POST', '/connect/account/github', urlencode({'csrf': session.data['csrf'], 'comments': '1', 'terms': '1', 'age': '1'}), headers)
        response = connection.getresponse()
        response.read()
        self.assertEqual(response.status, 303)
        self.assertEqual(urlsplit(response.getheader('Location')).hostname, 'github.com')


if __name__ == '__main__':
    unittest.main()
