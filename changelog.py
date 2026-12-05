"""Separate bot release notes from authenticated site/operations notes."""
RELEASES = [('v1.0.0-beta.44', 'HTML 댓글도 읽기 쉽게', 'Readable HTML comments', [('Cloudflare Pages 등에서 보내는 HTML 배포 댓글의 표·링크·코드·줄바꿈을 Discord에서 읽기 좋은 형식으로 표시합니다.', 'HTML deployment comments from services such as Cloudflare Pages now show readable tables, links, code and line breaks in Discord.'), ('이미지 뒤에 HTML 태그가 남지 않도록 개선하고, 코드 예시 안의 HTML은 원문 그대로 유지합니다.', 'HTML tags no longer remain after images, while HTML examples inside code stay literal.')]), ('v1.0.0-beta.43', '종료·병합 알림을 한눈에', 'Closure and merge alerts at a glance', [('연달아 오는 Issue 종료와 PR 종료·병합 알림을 같은 종류끼리 모아 보여줍니다. 첫 알림은 바로 보내고, 후속 알림은 기존 카드를 갱신합니다.', 'Consecutive issue closures and PR closures or merges share a card by type. The first alert is immediate; later alerts update the existing card.'), ('Issue와 PR의 제목, Closed 또는 Merged 처리자, 스레드와 GitHub 링크를 각 항목에 함께 표시합니다.', 'Each item includes its issue or PR title, the person who closed or merged it, and links to its thread and GitHub.')]), ('v1.0.0-beta.42', '중복 멘션 표시와 전송 처리 개선', 'Cleaner mentions and leaner delivery', [('연결된 사람의 이름은 카드 안에만 표시하며, 카드 밖의 중복 멘션과 별도 멘션 알림을 없앴습니다.', 'Linked names appear only inside notification cards, without duplicate outside mentions or mention pings.'), ('오래된 기록의 불필요한 조회와 같은 알림 처리 중 반복되는 채널 정보 조회를 줄였습니다.', 'Reduced unnecessary old-history reads and repeated channel metadata requests during notification delivery.')]), ('v1.0.0-beta.41', '처음 안내부터 더 읽기 쉬운 알림까지', 'A first-time guide and clearer notifications', [('처음 연결할 때 서버당 하나의 threadle-guide 채널에 사용법을 한 번 안내합니다. 다른 저장소를 추가해도 반복하지 않습니다.', 'First-time setup adds one threadle-guide channel per server with a one-time getting-started guide, without repeating it for additional repositories.'), ('Current Status에 상태를 변경한 사람을 표시하고, 병합 알림에는 PR 제목과 병합자를 함께 보여줍니다.', 'Current Status includes the person who changed it; merge alerts include the PR title and merger.'), ('PR 재알림과 일일·주간 현황은 숫자 요약, 항목 번호 링크와 제목을 나눠 더 쉽게 읽을 수 있습니다.', 'PR reminders and daily/weekly snapshots separate counts, numbered links and titles for easier reading.')]), ('v1.0.0-beta.39', '댓글 삭제 연동과 리뷰 줄 번호', 'Comment deletion sync and review line numbers', [('코드 강조와 간결한 표시를 유지하면서 실제 GitHub 줄 번호를 함께 보여줍니다. 기존 리뷰 카드도 한 번 갱신합니다.', 'Code reviews retain language highlighting and their compact layout while showing actual GitHub line numbers. Existing tracked cards refresh once.'), ('Discord에서 전송한 원본 댓글을 지우면 연결된 GitHub 댓글도 삭제합니다. 리뷰 답글을 정리하는 봇의 자동 삭제는 구분합니다.', 'Deleting a forwarded Discord original removes its linked GitHub comment. Automatic bot cleanup of review inputs stays separate.')]), ('v1.0.0-beta.38', '양방향 댓글 삭제 반영', 'Two-way comment deletion', [('Discord에서 GitHub로 보낸 일반 댓글을 GitHub에서 삭제하면 원본 Discord 메시지도 정리합니다.', 'Deleting a comment on GitHub also removes its original Discord input when it was forwarded by Threadle.'), ('Discord에서 별도로 수정한 내용과 다른 서버의 메시지는 보호하며, 메시지 관리 권한이 필요하면 안내합니다.', 'Locally edited Discord content and other servers are protected. Missing Manage Messages permission is explained.')]), ('v1.0.0-beta.37', '더 읽기 쉬운 알림', 'Clearer notifications', [('설명의 길이·이미지 배치가 바뀌면 새 설명 묶음을 전송한 뒤 이전 설명만 정리해 댓글 사이에 설명이 흩어지지 않게 합니다.', 'When description length or image layout changes, the new description is sent together before the old group is removed; comments stay intact.'), ('코드 리뷰의 불필요한 줄 번호·들여쓰기를 줄이고 언어별 강조를 적용합니다. 숨겨진 HTML 주석은 표시하지 않으며, 기존 리뷰 카드도 한 번 갱신합니다.', 'Code reviews use language highlighting with less gutter and indentation clutter. Hidden HTML comments stay hidden, and tracked review cards refresh once.'), ('열린 PR 재알림은 기능을 켜거나 간격을 바꾼 시각부터 같은 주기로 모아 보냅니다. 열린 PR·리뷰 대기·초안 개수를 한눈에 보여줍니다.', 'Open PR reminders follow one schedule from when the feature is enabled or its interval changes, with open, awaiting-review and draft counts at a glance.')]), ('v1.0.0-beta.36', '한눈에 보는 저장소 활동', 'Repository activity at a glance', [('github-alert의 일반 활동을 저장소별 카드로 모아 작업마다 스레드 링크를 표시합니다. 같은 변경은 반복 표시하지 않습니다.', 'Ordinary github-alert activity is grouped by repository, with a thread link for each item and no repeated activity labels.'), ('즉시 알림은 바로 보내고 같은 1분 안의 후속 활동은 기존 카드를 갱신합니다. CI/CD 실패·충돌 경고는 별도로 즉시 전달합니다.', 'Immediate alerts arrive at once; follow-up activity in the same minute updates the existing card. CI/CD failures and conflict warnings remain separate and immediate.')]), ('v1.0.0-beta.35', '커밋 알림 중복 방지', 'Prevent duplicate commit notifications', [('같은 PR의 같은 커밋 변경이 반복 도착해도 스레드와 알림 채널에 한 번만 전달합니다.', 'Repeated deliveries of the same PR commit transition notify the thread and alert channel only once.'), ('전송을 재시도하거나 서버가 재시작돼도 중복을 줄이며, 다른 PR과 서버의 알림은 각각 유지합니다.', 'Retries and restarts reuse the original notification, while separate PRs and Discord servers keep their own updates.')]), ('v1.0.0-beta.34', '코드 리뷰를 더 쉽게 확인', 'Clearer code reviews', [('코드 리뷰 카드에 리뷰가 달린 실제 코드와 주변 줄을 표시합니다. 기존 카드도 한 번 갱신합니다.', 'Code-review cards show the reviewed code and nearby lines. Existing tracked cards refresh once.'), ('계정을 연결하지 않은 사람의 종합 리뷰가 GitHub로 표시되던 문제를 수정했습니다.', 'Fixed overall reviews showing GitHub instead of the author when no Discord account was linked.'), ('알림이 없을 때의 서버 처리 부담을 줄이고 새 알림은 바로 처리합니다.', 'Reduced idle server work while keeping new notifications immediate.')]), ('v1.0.0-beta.33', '리뷰 대화와 이미지 전송 개선', 'Review sync and media fixes', [('종합 리뷰와 코드·파일 리뷰를 순서대로 전달하고, 수정·삭제한 댓글을 기존 카드에 반영합니다.', 'Overall reviews and code conversations arrive in order; edited and deleted comments update existing cards.'), ('이전에 반영되지 않은 리뷰 댓글 삭제도 한 번 정리합니다. 첫 댓글을 삭제하면 해당 대화 카드 전체를 지웁니다.', 'Previously missed review deletions are reconciled once. Deleting a conversation root removes its entire card.'), ('Discord에서 보낸 이미지·GIF 파일과 GIF 선택기의 미리보기를 GitHub 댓글에 표시하도록 개선했습니다.', 'Improved image/GIF attachments and GIF-picker previews in comments sent from Discord to GitHub.')]), ('v1.0.0-beta.32', '내 계정으로 이어지는 대화', 'Conversations with your own account', [('각자 /account connect로 GitHub 계정을 연결하고, 서버별로 자동 멘션과 Discord 댓글 전송을 선택할 수 있습니다.', 'Use /account connect to link your own GitHub identity and choose mentions and comment forwarding per server.'), ('Discord 답장으로 GitHub 원문을 인용하거나 코드 리뷰에 답하고, 카드 반영 후 입력을 정리합니다. 연결된 팀원의 멘션도 이어집니다.', 'Reply in Discord to quote GitHub comments or answer code reviews. Review cards update before inputs are removed, with mentions of linked teammates.'), ('종합 리뷰가 개별 코드 리뷰보다 먼저 도착하며, 댓글 날짜와 시각을 더 간결하게 표시합니다.', 'Overall reviews arrive before their code-review cards, with shorter local dates and times beside comment authors.')]), ('v1.0.0-beta.31', '업데이트 후 안정적인 연결', 'Reliable connections after updates', [('업데이트 직후 알림 연결이 끊길 수 있던 문제를 수정했습니다.', 'Fixed a startup issue that could interrupt notifications immediately after an update.')]), ('v1.0.0-beta.30', '병합 방향을 더 쉽게 확인', 'Clearer merge direction', [('PR 브랜치를 병합 대상 ← 작업 브랜치 순서로 표시합니다.', 'PR branches show the merge destination on the left: base ← head.'), ('긴 설명의 뒷부분과 Details가 숨겨지는 문제를 수정했습니다.', 'Fixed long descriptions hiding continuation text and final Details.')]), ('v1.0.0-beta.29', '설명 수정과 재시작 안내', 'Description edits and restart notices', [('PR 설명을 수정하면 기존 설명은 갱신하고, 다시 읽을 수 있도록 짧은 안내와 바로가기를 남깁니다.', 'PR description edits update the original card and add a short notice linking back to it.'), ('Threadle 서버가 다시 시작될 때 Discord 서버마다 한 번만 알리고, 준비되면 같은 메시지를 갱신합니다.', 'A restart notice is sent once per Discord server, then updated in place when processing resumes.')]), ('v1.0.0-beta.28', '코드 리뷰 대화를 한 카드에', 'Code review conversations in one card', [('코드·파일 리뷰에 종합 리뷰 링크를 표시하고, 답글과 작성 시간을 같은 알림에 이어서 보여줍니다.', 'Code and file review cards link to their parent review and keep replies, authors and timestamps together.'), ('리뷰 대화가 Unresolved면 빨강, Resolved면 초록으로 기존 카드를 갱신합니다.', 'Review conversation cards update in place: red for Unresolved and green for Resolved.')]), ('v1.0.0-beta.27', '이미지 알림을 더 깔끔하게', 'Cleaner image notifications', [('이미지·GIF 위에 중복 표시되던 Image 링크를 없애고 본문과 이미지만 보여줍니다.', 'Images and GIFs appear with the original text, without a redundant Image link.')]), ("v1.0.0-beta.24","알림 표시와 이미지 순서 개선","Cleaner notifications and ordered media",[("알림 아래 내부 식별자를 숨기고, 이미지·GIF를 본문의 읽는 순서대로 표시합니다.","Internal identifiers are hidden, and images and GIFs follow their original reading order."),("PR 관리 정보가 Issue 스레드로 잘못 분류되는 경우를 수정했습니다.","Fixed PR metadata being incorrectly routed to Issue threads."),("새 항목·댓글·리뷰 알림은 유지하며, 라벨·담당자 등 관리 정보 변경은 github-alert에서 생략합니다.","New items, comments and reviews remain visible; routine metadata changes no longer create github-alert notifications.")]), ('v1.0.0-beta.22','스레드 목록에서 현재 상태 확인','Current state in thread titles',[('PR·Issue·Discussion의 스레드 제목 앞에 현재 상태를 표시하고 상태 변화에 맞춰 갱신합니다.','PR, issue and discussion thread titles show their current state at the beginning and update as it changes.'), ('상태 변화는 스레드에 새 메시지를 보내지 않고 기존 카드와 제목에 반영합니다.', 'State changes update existing cards and thread titles instead of posting new thread messages.')]), ('v1.0.0-beta.21','현재 상태와 이벤트 색상 구분','Separate current state from event colors',[('제목 아래 Current Status에서 상태를 확인하며 설명 카드도 같은 상태 색상으로 갱신합니다.','Current Status appears below the title, and description cards update to the same current-state color.'),('리뷰 승인·변경 요청, Issue·Discussion의 상태 이벤트를 색상으로 구분하고 Discussion 고정·해제 알림을 생략합니다.','Reviews and issue/discussion events use distinct colors; discussion pin/unpin notifications are omitted.'),('Discussion은 답변 채택 상태를 Closed보다 우선해 표시합니다.','An accepted answer takes precedence over Closed when displaying discussion state.')]), ('v1.0.0-beta.20','설정 변경을 함께 확인','Visible settings changes',[('/settings로 설정을 바꾸면 변경한 사람과 전후 값을 github-alert에 알립니다. 방해금지 중에는 무음으로 전달합니다.','Settings changes announce the actor and before/after values in github-alert, silently during Do Not Disturb.'),('/settings-history로 최근 변경 기록을 확인할 수 있습니다.','Use /settings-history to see recent settings changes.')]), ('v1.0.0-beta.19','설명과 세부 정보 표시 개선','Clearer descriptions and details',[('라벨·담당자 값은 코드로 구분하고, 긴 설명의 Details는 마지막에 표시합니다. Draft PR의 설명은 회색으로 구분합니다.','Labels and assignee values use inline code, Details follow long descriptions, and draft PR descriptions use gray.'),('방해금지 중에도 새 스레드를 바로 생성합니다. 이전에 대기한 스레드도 다시 전달합니다.','New threads are created immediately during Do Not Disturb, including previously deferred topics.')]), ('v1.0.0-beta.18','처음 알림에서 세부 정보 갱신','Keep details in the original notification',[('라벨·담당자·마일스톤 등 변경을 처음 설명 알림의 Details·Labels에 반영합니다.','Labels, assignees and milestones update Details and Labels in the original description message.'),('Discussion의 Answered는 파란색, 일반 댓글은 회색으로 구분합니다.','Answered discussions use blue; ordinary comments use gray.')]), ('v1.0.0-beta.15',
  '설정 변경 알림을 한 카드로',
  'One card for metadata changes',
  [('라벨·담당자·유형·마일스톤 변경을 시간 제한 없이 하나의 상태 카드에 반영합니다.',
    'Labels, assignees, types and milestones update one state card without a time limit.')]),
 ('v1.0.0-beta.14',
  '오류 발생 시 알림 처리 개선',
  'Keep notifications moving during retries',
  [('일부 알림의 재시도가 다른 알림을 오래 지연시키지 않도록 개선했습니다.',
    'Retries for one notification no longer hold other ready notifications unnecessarily.')]),
 ('v1.0.0-beta.12',
  '바로 전송하고 변경은 갱신',
  'Immediate notifications with editable updates',
  [('알림을 기다리지 않고 보내며, 연속된 라벨·담당자 등 설정 변경은 기존 메시지를 갱신합니다.',
    'Notifications send without a batching delay; related label, assignee and other metadata changes update the '
    'existing message.')]),
 ('v1.0.0-beta.11',
  '변경이 있을 때만 충돌 확인',
  'Event-driven conflict checks',
  [('충돌 확인을 PR 변경·병합·Push 이벤트 중심으로 바꿔 불필요한 정기 조회를 제거했습니다.',
    'Conflict checks follow PR changes, merges and Push events, without periodic repository scans.')]),
 ('v1.0.0-beta.10',
  'PR 충돌 긴급 알림',
  'Merge conflict alerts',
  [('PR 스레드와 github-alert에 Merge conflict를 알립니다. 방해금지 시간에도 긴급 경고를 전달합니다.',
    'Merge conflicts appear in the PR thread and github-alert, with urgent alerts even during Do Not Disturb.'),
   ('충돌이 해결되면 기존 경고를 Conflict resolved로 갱신합니다.',
    'When conflicts are resolved, the existing warning changes to Conflict resolved.')]),
 ('v1.0.0-beta.9',
  '방해금지 시간의 새 스레드 알림 개선',
  'Quieter new topics during Do Not Disturb',
  [('방해금지 시간에는 새 항목의 시작 메시지만 무음으로 보내고, 스레드와 상세 소식은 시간이 끝난 뒤 순차적으로 전달합니다.',
    'During Do Not Disturb, new topics show a silent starter card; threads and details follow gradually after it '
    'ends.')]),
 ('v1.0.0-beta.8',
  '긴 설명과 요약 링크',
  'Long descriptions and digest links',
  [('긴 설명을 끝까지 읽을 수 있도록 나눠 보내고, 요약의 PR 제목에 바로가기 링크를 추가했습니다.',
    'Long descriptions are split into readable messages, and digest PR titles now link directly to each PR.'),
   ('GitHub에서 삭제한 댓글은 Discord 알림에서도 함께 정리합니다.',
    'Comments deleted on GitHub are also removed from Discord notifications.')]),
 ('v1.0.0-beta.7',
  '삭제된 Issue 정리 수정',
  'Deleted issue cleanup',
  [('Issue를 삭제하면 연결된 시작 메시지와 스레드도 정상적으로 정리됩니다.',
    'Deleting an issue now correctly removes its starter message and thread.')]),
 ('v1.0.0-beta.6',
  '현재 상태와 요약을 더 편하게',
  'Clearer states and independent digests',
  [('시작 카드에서 Open·Draft·Closed·Merged·Answered 상태를 확인할 수 있습니다. 삭제한 Issue·Discussion은 스레드도 정리합니다.',
    'Starter cards show Open, Draft, Closed, Merged or Answered. Deleted issues and discussions also have their '
    'threads removed.'),
   ('일일·주간 요약을 각각 켜고 끌 수 있습니다. /settings도 관련 항목끼리 모았습니다.',
    'Daily and weekly digests can be switched on independently. Related /settings options are grouped together.'),
   ('방해금지 중 메시지는 무음으로 보내고 종료 후 변경된 항목을 모아 안내합니다. 새 스레드 생성 알림음은 남을 수 있습니다.',
    'Messages are silent during Do Not Disturb, followed by a catch-up roundup. New-thread creation sounds may '
    'still occur.')]),
 ('v1.0.0-beta.5',
  '수정된 내용은 같은 메시지에',
  'Keep edited content in place',
  [('설명·댓글을 수정하면 기존 알림도 갱신됩니다. 새 커밋 알림에는 커밋 제목을 보여줍니다.',
    'Description and comment edits update the existing notification. New commits show their commit titles.'),
   ('여러 서버로 보내는 알림을 개선하고 Markdown을 더 읽기 쉽게 표시합니다.', 'Improved multi-server delivery and Markdown readability.')]),
 ('v1.0.0-beta.4',
  '처음 연결하기 더 쉽게',
  'An easier first connection',
  [('연결한 저장소의 첫 안내와 현황을 보내드립니다. 알림 언어도 저장소마다 선택할 수 있습니다.',
    'New repository connections receive a welcome and snapshot. Each repository can have its own notification '
    'language.'),
   ('상태 알림에서 설명을 반복하지 않도록 개선했습니다.', 'Reduced repeated descriptions in status updates.')]),
 ('v1.0.0-beta.3',
  '더 안정적인 알림',
  'More reliable notifications',
  [('서비스가 중단됐을 때 복구를 개선했습니다. CI/CD 상태 메시지는 무음으로 전달합니다.',
    'Improved recovery after interruptions. CI/CD status messages arrive silently.')]),
 ('v1.0.0-beta.2',
  'CI/CD 진행 상황과 이미지',
  'CI/CD progress and images',
  [('CI/CD 시작부터 완료까지 같은 메시지에서 상태와 브랜치를 확인할 수 있습니다. 실패는 alert에서도 알려드립니다.',
    'Follow CI/CD status and branch from start to finish in one message. Failures also appear in alert.'),
   ('비공개 이미지·GIF 전달을 개선하고, 여러 이미지는 세로로 보여줍니다. 중단 중 누락된 알림 복구도 추가했습니다.',
    'Improved private images and GIFs, with multiple images shown vertically. Added recovery for missed '
    'notifications.')]),
 ('2026.11.02.5',
  'CI 실패와 이미지 전달 개선',
  'CI failures and image delivery',
  [('PR에 연결되지 않은 실패 실행도 CI 채널과 alert에서 확인할 수 있습니다.',
    'Failed runs without a linked PR are visible in the CI channel and alert.'),
   ('이미지 전달을 개선했습니다.', 'Improved image delivery.')]),
 ('2026.11.02.4',
  '비공개 이미지와 GIF',
  'Private images and GIFs',
  [('비공개 저장소의 이미지와 GIF도 Discord에서 볼 수 있습니다.',
    'Images and GIFs from private repositories can now appear in Discord.')]),
 ('2026.11.02.2',
  '간결한 알림과 이미지',
  'Cleaner notifications and images',
  [('종료·병합 알림의 반복 설명을 줄이고 열린 PR 재알림을 목록으로 모았습니다.',
    'Reduced repeated descriptions in close/merge updates and grouped open-PR reminders into lists.'),
   ('큰 이미지와 GIF 전달을 개선했습니다.', 'Improved large image and GIF delivery.')]),
 ('2026.11.01.4',
  '항목별로 보기 좋은 알림',
  'Clearer notifications for each item',
  [('PR·Issue·Discussion에 맞는 정보를 보여주고 연이어 들어온 변경을 모아서 전달합니다.',
    'Show relevant information for PRs, issues and discussions, and group related changes.'),
   ('/summary에서 연결된 저장소의 열린 항목을 제목과 링크로 확인할 수 있습니다.',
    'Use /summary to browse open items across connected repositories with titles and links.')]),
 ('2026.11.01.2',
  '계정과 개인정보 안내',
  'Account and privacy guidance',
  [('새 명령어는 봇을 다시 초대하지 않아도 사용할 수 있습니다.', 'New commands become available without reinviting the bot.')]),
 ('2026.11.01',
  '알림과 현황 요약 개선',
  'Better updates and snapshots',
  [('변경된 내용과 작성자·브랜치를 보기 쉽게 표시하고 불필요한 반복 설명을 줄였습니다.',
    'Made changes, authors and branches easier to read, with less repeated text.'),
   ('PR·Issue 현황 요약과 열린 PR 재알림을 개선했습니다.', 'Improved PR and issue digests and reminders for open PRs.')]),
 ('Beta',
  '팀별 알림 설정',
  'Team notification settings',
  [('작업 영역별 PR 분류, 알림 묶기, 예약 요약과 /settings를 추가했습니다.',
    'Added PR routing by work area, batched notifications, scheduled digests and /settings.')]),
 ('Beta',
  'Threadle 첫 공개',
  'Meet Threadle',
  [('GitHub 저장소를 연결하면 Discord 알림 채널을 자동으로 준비합니다.',
    'Connect a GitHub repository to automatically set up Discord notification channels.'),
   ('PR·Issue·Discussion의 활동을 각각 하나의 스레드에 모아 보여줍니다.',
    'Keep each PR, issue and discussion together in its own thread.')])]

ADMIN_RELEASES = [('v1.0.0-beta.40', '제품·관리 화면 정리', 'Clearer product and administration pages', [('최근 협업 기능을 선택형 예시로 소개하고, 연결 방법·요금제·FAQ와 모바일 화면의 정보 흐름을 정리했습니다.', 'Selectable examples explain recent collaboration features, with clearer setup, pricing, FAQ and mobile layouts.'), ('관리자는 서버별 연결·설정·계정과 대화 이벤트를 구분해 확인합니다. API 사용량은 조회 버튼을 누를 때만 갱신합니다.', 'Administration separates server connections, settings, linked accounts and conversation events. API usage still refreshes only on request.')]), ('v1.0.0-beta.39', '대화 이벤트 기록', 'Conversation event records', [('관리 채널·스레드의 이벤트와 처리 결과를 본문 없이 기록합니다. 삭제 주체를 알 수 없는 이벤트는 추정하지 않고 감사 로그를 별도로 보관합니다.', 'Managed conversation events and outcomes are logged without message bodies. Unknown deletion actors stay unknown, with audit evidence stored separately.')]), ('v1.0.0-beta.38', '배포 중 서버 종료 확인 개선', 'Reliable receiver stop checks', [('Windows 포트 목록 대신 실제 로컬 연결과 서버 프로세스 상태로 종료를 확인합니다. 종료가 확인되지 않으면 파일을 교체하지 않습니다.', 'Deployment checks the actual local connection and receiver identity instead of Windows TCP inventory. Unconfirmed shutdown never replaces files.')]), ('v1.0.0-beta.36', '서버별 계정 연결 확인', 'Server account overview', [('관리자 페이지에서 서버별로 연결한 GitHub 계정과 자동 멘션·댓글 전송 설정을 확인할 수 있습니다.', 'Administrators can view linked GitHub identities and mention/comment preferences for each server.'), ('검증된 배포 파일을 전달하도록 바꿔 운영 노트북에서 압축 해제가 지연되던 경로를 제거했습니다.', 'Deployment uses verified workflow artifacts, avoiding the notebook checkout archive-extraction bottleneck.')]), ('v1.0.0-beta.32', '사이트에서 협업 기능 확인', 'Explore collaboration on the website', [('메인·기능 페이지에서 내 계정으로 답장하기, 양방향 멘션, 코드 리뷰 대화를 예시로 소개합니다.', 'The home and features pages show personal replies, connected mentions, and code review conversations.'), ('개인 계정 연결 방법과 양방향 댓글의 지원 범위를 안내합니다.', 'Setup and FAQ explain personal account linking and the scope of two-way comments.')]), ('v1.0.0-beta.31', '배포 후 정상 동작 확인 강화', 'Stronger post-deployment checks', [('이벤트 처리 준비 상태와 암호화 완료 후의 지속 응답을 확인한 뒤 배포 성공으로 표시합니다.', 'Deployment success now requires event-processing readiness and sustained health after encryption finalization.')]), ('v1.0.0-beta.30', '자동으로 이어지는 기능 예시', 'Feature examples on repeat', [('네 가지 기능 예시가 차례로 반복 재생됩니다. 직접 선택하거나 일시정지할 수도 있습니다.', 'All four feature examples play in turn and repeat. You can still select, pause or replay them.')]), ('v1.0.0-beta.29', '기능 예시 흐름 정리', 'Clearer feature examples', [('기능 페이지도 메인과 같은 예시 구조를 사용하며, 프로필에서 스레드로 연결선을 표시합니다.', 'Feature examples share the home preview structure, with a connector from the bot avatar to its thread.'), ('메인·기능 예시의 메시지와 스레드가 순서대로 나타나며, 표시된 메시지 수가 함께 바뀝니다.', 'Home and feature previews reveal messages and threads in order, updating the message count as they appear.')]), ("v1.0.0-beta.26","기능을 직접 보는 예시","Interactive feature examples",[("기능 항목을 선택하면 해당 Discord 예시로 전환됩니다. 요금제의 Pro 저장소 수와 비공개 데이터 보호 안내를 갱신했습니다.","Choose a feature to see its Discord example. Updated Pro repository limits and private-data protection information.")]), ("v1.0.0-beta.25","이벤트 DB와 백업 보호","Encrypted event state and backups",[("연결 설정과 대기 알림을 유지하면서 관리 DB·자동 백업을 암호화하고, 안전한 전환·복구 절차를 추가했습니다.","State databases and managed backups are encrypted while preserving connections and pending notifications, with verified migration and recovery.")]), ("v1.0.0-beta.24","새 저장소 연결 이메일 구독","Email subscriptions for new connections",[("관리자 페이지에서 새 저장소 연결 이메일을 구독·해제하고 발송 대기 상태를 확인할 수 있습니다. 메일 발송 계정 설정이 필요합니다.","Administrators can subscribe to new-connection emails and view pending delivery status. A configured mail sender is required."),("저장소 연결 전에 전달 내용과 Discord 공개 범위를 더 분명히 안내합니다.","Repository setup makes forwarded content and the Discord audience clearer.")]), ('v1.0.0-beta.23','API 사용량 수동 조회','Manual API usage checks',[('관리자 페이지에서 조회 버튼으로 GitHub 한도와 Discord의 최근 요청 제한 정보를 확인할 수 있습니다. 자동 조회는 하지 않습니다.','Use Refresh in administration to view GitHub quotas and recently observed Discord limits. No automatic queries.')]), ('v1.0.0-beta.22','스레드 상태 미리보기','Thread-state previews',[('홈페이지 예시의 스레드 미리보기와 헤더에도 현재 상태를 표시합니다.','Homepage thread previews and headers now show the current state.')]), ('v1.0.0-beta.21','상태 표시 예시 정리','Updated status previews',[('홈페이지 예시도 제목 아래 Current Status를 표시하도록 맞췄습니다.','Homepage previews now show Current Status below the title.')]), ('v1.0.0-beta.19','설정 조회 화면 정리','Clearer settings overview',[('현재 설정을 그룹별 표 형태로 정리해 항목과 값을 쉽게 비교할 수 있습니다.','Current settings use grouped rows with clearly aligned names and values.')]), ('v1.0.0-beta.18','여유로운 예시와 지원 커뮤니티','Readable previews and support community',[('예시의 시작과 상태 변경 뒤 여유를 늘리고, 요금제 버튼 정렬과 기능 비교표를 보완했습니다.','Previews allow more time before arrival and after state changes; plan buttons and feature comparisons are improved.'),('FAQ에 Threadle Support 커뮤니티 바로가기를 추가했습니다.','The FAQ now links to the Threadle Support community.')]), ('v1.0.0-beta.17',
  '실제 알림 예시와 운영 화면 개선',
  'Realistic previews and administration improvements',
  [('실제 알림 문구와 상태별 카드 색상을 예시에 반영하고, 패치노트도 봇·사이트 변경으로 나눴습니다.',
    'Previews use actual status wording and colors; bot and site changelogs are now separate.'),
   ('서버 요금제와 연결별 현재 알림 설정을 확인할 수 있습니다.',
    'View server plans and current notification settings for each connection.'),
   ('수동 ZIP 업데이트를 제거했습니다. 기존 자동 배포를 사용합니다.',
    'Removed manual ZIP updates; existing automatic deployment remains available.')]),
 ('v1.0.0-beta.16',
  '운영 데이터 복구 대비 보완',
  'Verified operational backups',
  [('운영 데이터를 자동 백업하고 관리자 화면에서 최근 복원 검증 시각을 확인할 수 있게 했습니다.',
    'Operational data is backed up automatically, with the last restore-check time visible to administrators.')]),
 ('v1.0.0-beta.13',
  '알림 전달 상태 확인 개선',
  'Delivery visibility improvements',
  [('관리자 화면에서 알림 전달 지연을 확인할 수 있도록 개선했습니다.', 'Administrators can now check notification delivery latency.')]),
 ('v1.0.0-beta.8',
  '사이트 사용성 개선',
  'Website improvements',
  [('모바일 CI 예시의 체크 표시를 수정하고 패치노트를 핵심 내용 중심으로 정리했습니다.',
    'Fixed mobile CI preview checkmarks and shortened the changelog to the changes that matter.')]),
 ('v1.0.0-beta.5',
  '사이트 사용성 개선',
  'Website improvements',
  [('작은 화면의 홈페이지 예시를 개선했습니다.', 'Improved homepage previews on small screens.')]),
 ('v1.0.0-beta.4',
  '사이트 사용성 개선',
  'Website improvements',
  [('연결 완료 화면과 채널 안내를 정리했습니다.', 'Simplified connection confirmation and channel guidance.')]),
 ('v1.0.0-beta.1',
  '베타 버전과 작동 예시',
  'Beta versions and previews',
  [('베타 버전 표시를 통일하고 예시 알림을 여유 있게 읽을 수 있도록 속도와 크기를 조절했습니다.',
    'Standardized beta version labels and adjusted preview timing and size for easier reading.')]),
 ('2026.11.02.9',
  '요약 작동 예시',
  'Digest previews',
  [('홈페이지에서 일일 요약과 /summary 결과를 미리 볼 수 있습니다.', 'Preview daily digests and /summary results on the homepage.')]),
 ('2026.11.02.8',
  '직접 눌러보는 예시',
  'Clickable previews',
  [('채널 목록을 눌러 예시를 바꾸고 자동 재생을 잠시 멈출 수 있습니다. CI 검사 과정도 보여줍니다.',
    'Switch examples from the channel list, pause autoplay and follow an illustrative CI run.')]),
 ('2026.11.02.7',
  '더 익숙한 Discord 미리보기',
  'A more familiar Discord preview',
  [('홈페이지 예시의 아이콘과 화면 구성을 Discord에 더 가깝게 다듬었습니다.',
    'Refined preview icons and layout to feel more like Discord.')]),
 ('2026.11.02.6',
  '연결 전 안내 개선',
  'Clearer guidance before connecting',
  [('저장소 연결 전 이용 조건과 알림 공개 범위를 더 분명하게 안내합니다. 개인정보 안내도 보완했습니다.',
    'Clarified connection requirements, who can see notifications and privacy information.')]),
 ('2026.11.02.5',
  '사이트 사용성 개선',
  'Website improvements',
  [('홈페이지 작동 예시를 개선했습니다.', 'Improved the homepage demonstration.')]),
 ('2026.11.02.2', '사이트 사용성 개선', 'Website improvements', [('모바일 화면을 개선했습니다.', 'Improved the mobile layout.')]),
 ('2026.11.02.1',
  '업데이트 안정성 개선',
  'Safer updates',
  [('업데이트 도중 문제가 생겼을 때 이전 상태로 복구하는 과정을 개선했습니다.', 'Improved recovery when an update encounters a problem.')]),
 ('2026.11.01.3',
  '모바일과 메뉴 개선',
  'Mobile and menu improvements',
  [('메뉴와 입력창을 통일하고 작은 화면에서도 설정과 예시를 보기 편하게 정리했습니다.',
    'Made menus and fields consistent, with clearer settings and previews on smaller screens.')]),
 ('2026.11.01.2',
  '사이트 사용성 개선',
  'Website improvements',
  [('이용약관과 개인정보 안내를 한국어·영어로 확인할 수 있습니다.', 'Terms and privacy information are available in Korean and English.')]),
 ('Beta',
  '사이트 사용성 개선',
  'Website improvements',
  [('한국어·영어 화면을 지원하며 베타 기간에는 무료로 사용할 수 있습니다.',
    'Korean and English are supported, with free access during beta.')])]


RELEASES.insert(0, ('v1.0.0-beta.45', 'PR 리뷰 무효화 알림 정리', 'Clearer PR review dismissals', [
    ('승인이나 변경 요청이 무효화되면 기존 리뷰 카드를 Dismissed로 갱신합니다.',
     'Dismissing an approval or changes request updates its original card to Dismissed.'),
    ('승인·변경 요청이 모두 무효화되면 PR 스레드와 github-alert에 GitHub에 기록된 사유를 한 번 안내합니다.',
     'When every approval or changes request is dismissed, the PR thread and github-alert receive one summary with the recorded reasons.'),
]))


RELEASES.insert(0, ('v1.0.0-beta.47', '진행 중인 작업을 한눈에', 'Find active work at a glance', [
    ('PR·Issue·Discussion 채널에서 진행 중인 작업을 고정 목록으로 확인할 수 있어요. 새 스레드는 비활동 7일 후 자동 보관됩니다.',
     'Pinned boards show active work in PR, Issue and Discussion channels. New threads archive after seven days of inactivity.'),
]))


RELEASES.insert(0, ('v1.0.0-beta.48', '원본 알림을 바로 고정', 'Pin original alerts', [
    ('진행 중인 PR·Issue·Discussion의 원본 카드를 각각 고정하고, 작업이 끝나면 자동 고정을 풉니다.',
     'Threadle pins the original cards for active PRs, issues and discussions and removes its pins when work ends.'),
]))


RELEASES.insert(0, ('v1.0.0-beta.49', '고정 시스템 알림 정리', 'Clean up pin notices', [
    ('Threadle이 원본 카드를 고정하면 Discord의 고정 안내만 지웁니다.', 'Threadle removes the Discord system notice after pinning an original card.'),
]))


RELEASES.insert(0, ('v1.0.0-beta.50', '연속 활동 알림 정리', 'Group consecutive activity alerts', [
    ('같은 항목의 최근 활동이 연속으로 오면 기존 카드를 갱신합니다.', 'Consecutive activity for the same topic updates the latest card.'),
    ('열린 PR 알림에 Threadle GIF 썸네일을 표시합니다.', 'Open PR reminders show the Threadle GIF thumbnail.'),
]))


RELEASES.insert(0, ('v1.0.0-beta.51', '완료된 항목의 자동 고정 해제', 'Unpin completed topics', [
    ('병합된 PR, 닫힌 Issue, 답변이 채택되거나 닫힌 Discussion의 자동 고정을 해제합니다.', 'Automatically unpin merged PRs, closed issues, and answered or closed discussions.'),
]))


RELEASES.insert(0, ('v1.0.0-beta.52', '알림 썸네일과 방해금지 안내', 'Alert thumbnails and quiet-hour notices', [
    ('승인, 병합 충돌과 해결, 열린 PR 현황에 지정된 이모지 썸네일을 표시합니다.', 'Approval, merge conflicts and resolutions, and open PR reminders use dedicated emoji thumbnails.'),
    ('방해금지를 설정한 연결은 시작과 종료 시간에 안내를 받습니다.', 'Connections with quiet hours enabled receive a notice at the start and end.'),
]))


RELEASES.insert(0, ('v1.0.0-beta.53', '주간 개발 요약', 'Weekly development summary', [
    ('지난 7일간 병합된 PR과 닫힌 이슈, 현재 리뷰 대기 PR을 모아 보여 줍니다.', 'See PRs merged and issues closed over the past seven days, plus PRs currently awaiting review.'),
]))

RELEASES.insert(0, ('v1.0.0-beta.54', '스레드 카드 멘션 알림', 'Thread card mention notifications', [
  ('연결 후 /account mentions-on으로 이 서버의 카드 안 멘션 알림을 켤 수 있습니다.',
   'After linking, use /account mentions-on to receive notifications from mentions inside cards in this server.'),
]))

RELEASES.insert(0, ('v1.0.0-beta.55', '기본 멘션 알림', 'Mention notifications by default', [
  ('계정 연결 시 멘션을 선택한 사용자는 별도 명령 없이 새 스레드 카드의 멘션 알림을 받습니다. /account mentions-off로 끌 수 있습니다.',
   'Linked users who enabled mentions receive notifications from new thread cards by default. Use /account mentions-off to turn them off.'),
]))

RELEASES.insert(0, ('v1.0.0-beta.56', '긴 카드의 멘션 처리', 'Mentions in long cards', [
  ('긴 스레드 카드를 여러 장으로 나눌 때 GitHub 멘션이 잘려 알림이 누락되는 문제를 수정했습니다.',
   'Fixed missing notifications when a GitHub mention fell across pages of a long thread card.'),
]))

RELEASES.insert(0, ('v1.0.0-beta.57', '수정으로 추가한 GitHub 멘션', 'Mentions added in GitHub edits', [
  ('GitHub에서 글이나 댓글을 수정해 새로 멘션한 사람에게 Discord 스레드에서 알림을 보냅니다.',
   'When a GitHub edit adds a mention, the newly mentioned person gets a notification in the Discord thread.'),
]))

RELEASES.insert(0, ('v1.0.0-beta.60', 'Discord 멘션 알림 재시도', 'Discord mention retries', [
  ('Discord 권한 조회가 일시적으로 실패하면 GitHub 멘션 알림을 다시 시도합니다.',
   'GitHub mention notifications are retried when Discord permission checks temporarily fail.'),
]))

RELEASES.insert(0, ('v1.0.0-beta.61', 'Discord 입력을 GitHub 댓글 카드로 정리', 'GitHub cards for forwarded Discord comments', [
  ('Discord에서 보낸 일반 댓글과 인용 답글은 같은 스레드의 GitHub 댓글 카드로 표시됩니다. 카드 반영 후 Threadle이 텍스트 원본을 자동 정리합니다.',
   'Ordinary comments and quoted replies from Discord appear as GitHub comment cards in the same thread. Threadle removes the original text message after the card appears.'),
  ('Discord에서 수정한 원본과 업로드한 파일이 들어 있는 일반 댓글·인용 답글은 보존합니다.',
   'Locally edited originals and ordinary comments or quoted replies with uploaded files are preserved.'),
]))

RELEASES.insert(0, ('v1.0.0-beta.62', '새 형식 Discord 카드에 답장', 'Reply to Discord Components V2 cards', [
  ('새 형식의 Threadle 카드에 답장할 때 카드가 가리키는 GitHub 원문을 인용할 수 있습니다.',
   'Replies to Threadle Components V2 cards can quote the linked GitHub source.'),
]))

RELEASES.insert(0, ('v1.0.0-beta.64', 'GitHub 웹훅 재전송 복구', 'GitHub webhook recovery', [
  ('재전송할 수 없는 이벤트에서 GitHub가 404를 반환해도 다른 웹훅의 재전송을 계속 요청합니다.',
   'Threadle continues requesting redelivery for other webhooks when GitHub returns 404 for an individual delivery.'),
]))

RELEASES.insert(0, ('v1.0.0-beta.65', '여러 장으로 나뉜 카드에 답장', 'Replies to multi-part cards', [
  ('이미지나 긴 내용으로 나뉜 Threadle 카드의 뒷부분에 답장해도 같은 GitHub 원문을 인용할 수 있습니다.',
   'Replies to later parts of Threadle cards split by images or long text can quote the same GitHub source.'),
]))

RELEASES.insert(0, ('v1.0.0-beta.66', '리뷰 답글 멘션과 짧은 수정 알림', 'Review reply mentions and shorter edit alerts', [
  ('멘션이 담긴 새 코드 리뷰 답글은 본문 카드에서 알림을 보냅니다. 글 수정으로 추가된 멘션은 원문 링크와 함께 한 줄로 보냅니다.',
   'New code review replies with mentions notify readers from the reply card. A mention added by an edit appears on one line with a source link.'),
]))

RELEASES.insert(0, ('v1.0.0-beta.67', '알림 처리 복구', 'Notification recovery', [
  ('Windows에서 저장된 설정을 잠깐 읽을 수 없으면, 알림을 계속 처리할 수 있도록 읽기를 재시도합니다.',
   'Threadle retries briefly when Windows interrupts access to saved settings, so delivery can continue.'),
]))

RELEASES.insert(0, ('v1.0.0-beta.68', '리뷰 카드에 답글 본문 표시', 'Review replies in context', [
  ('코드 리뷰 카드에서 답글 본문을 대화 순서대로 바로 읽을 수 있습니다.',
   'Read code review replies in order directly in the conversation card.'),
]))

RELEASES.insert(0, ('v1.0.0-beta.69', '멘션 알림에서 대화로 이동', 'Open the conversation from a mention', [
  ('코드 리뷰 답글과 글 수정으로 추가된 멘션은 짧은 카드로 알려줍니다. 제목을 누르면 Discord의 본문 카드로 이동합니다.',
   'Short cards notify you about mentions in review replies or edits. Click the title to open the original card in Discord.'),
]))

def content(t,admin=False):
    title=t('사이트·관리자 패치노트','Website & administration changelog') if admin else t('Threadle 패치노트','Threadle changelog')
    intro=t('사이트와 운영 관리 화면의 변경 사항입니다.','Changes to the website and operational administration.') if admin else t('Discord에서 사용하는 Threadle의 새 기능과 개선 사항입니다.','New features and improvements to Threadle in Discord.')
    body='<section class="changelog-page"><h1>'+title+'</h1><p class="page-intro">'+intro+'</p>'
    if admin:body+='<p><a href="/connect/admin">'+t('관리자로 돌아가기','Back to administration')+'</a></p>'
    for version,ko,en,items in (ADMIN_RELEASES if admin else RELEASES):
        body+='<article class="patch-entry"><p class="patch-label">'+version+'</p><div class="card"><h2>'+t(ko,en)+'</h2><ul>'
        body+=''.join('<li>'+t(ko,en)+'</li>' for ko,en in items)
        body+='</ul></div></article>'
    return body+'</section>'
