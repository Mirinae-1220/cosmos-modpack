# cosmos 서버 운영과 이전 안내 (Iris용)

주인은 2026-12-06부터 약 20개월 동안 휴대폰으로만 연락할 수 있습니다. 이 문서만 보고 혼자 진행할 수 있게 썼습니다. 확실하지 않으면 멈추고 디스코드로 주인에게 묻습니다. IRIS_PROMPT의 절대 규칙(접속자 0명일 때만 재시작, `ftbquests reload` 금지, 비밀 정보 공개 금지)이 여기에도 그대로 적용됩니다.
이 문서와 server/IRIS_PROMPT.md가 기준입니다. C:\cosmos-server\CODEX_HANDOFF.md는 2026-12-06 아침의 과거 기록이라, 내용이 다르면 이 문서를 따릅니다.

## 0-1. 본 서버는 VPS입니다 (2026-12-06 주인 결정, 2026-12-07 04:05 이전 완료)

- 이전 기록(2026-12-07): 03:04 접속자 내보냄, 03:05 저장 끝, 자바 종료까지 4분(03:08:57), 묶기 115초(17.5GB, 월드 16GB), 전송 03:10~04:00(약 45Mbps), 풀기와 기동 197초, 퀘스트 432개, 오류 줄 230개. 같은 시각 Cloudflare `mc`를 CNAME(stellaris.kro.kr)에서 A(VPS IP, DNS only)로 바꿈. minipc 예약 작업 "COSMOS Minecraft offsite backup" 삭제, GitHub 배포 키 "mainpc push (Iris over SSH)" 삭제, mainpc 예약 작업 `cosmos-server` 사용 안 함(NO_AUTOSTART도 그대로), Iris 지시문은 swap-to-vps.py로 VPS용으로 바꿈.
- 집(KT)에서 VPS로 올리는 속도는 연결 1개 약 40Mbps, 여러 개를 합쳐도 약 75Mbps가 한계입니다(2026-12-07 측정, 집에서 서울로는 200Mbps 넘음). KT에서 NTT를 거쳐 Contabo 도쿄로 나가는 해외 구간 탓으로 봅니다. VPS에서 집 NAS 방향은 약 150Mbps로 빠릅니다. 큰 파일을 VPS로 올릴 일이 생기면 시간을 넉넉히 잡습니다.
- 보안(2026-12-07 주인 승인): VPS SSH는 키로만 접속합니다(`/etc/ssh/sshd_config.d/10-cosmos-keyonly.conf`: PasswordAuthentication no, PermitRootLogin prohibit-password). minipc와 mainpc의 `~/.ssh/cosmos_contabo` 키로 들어갑니다. 키를 잃으면 Contabo 웹 콘솔(VNC)에서 root 비밀번호로 들어가 고칩니다. 화이트리스트는 꺼 둡니다(white-list=false). 2026-12-07 주인 결정: 친구가 더 들어올 수 있어서 지금은 켜지 않음. 12-05~06에 모르는 계정 MinecartMadison이 해외 IP에서 여러 번 접속을 시도했습니다. 12-16, 12-19 에도 다시 시도했지만 모드 목록이 맞지 않아(Incompatible) 들어오지 못했습니다. 2026-12-19 주인 확인: BONKGD08625(12-13 첫 접속)는 아는 친구이고, 화이트리스트는 계속 끕니다. 다만 모드팩 저장소와 접속 주소가 공개라 모드를 맞추면 들어올 수 있으니, 매일 점검에서 처음 보는 이름이 실제로 접속하면 바로 보고합니다. 모르는 사람이 들어와도 화이트리스트는 켜지 않습니다(2026-12-19 주인 결정).
- 성능(2026-12-07): VPS 코어 하나가 mainpc(Ryzen 7 9800X3D)보다 약 3.4배 느립니다. 이전 직후 친구 1명 접속에 오버월드가 8~14 TPS까지 떨어져서 /srv/cosmos/server.properties 를 view-distance 10→8, simulation-distance 8→6 으로, config/sable-server.toml 의 sub_level_substeps_per_tick 를 2→1 로 줄였습니다(백업 /root/*.bak-20261207). 2026-12-07 14:39~15:13 친구 1명 접속에 40~60ms/tick(한 번 2.5 TPS)이었고, 스레드 덤프에서 시간의 약 절반이 여러 모드의 몹 tick 에 고루 퍼져 있어서 15:21 에 simulation-distance 를 6→5 로 더 줄였습니다(백업 /root/server.properties.bak-20261207-sim6). 17:36~18:00 친구 2명 동시 접속에 전체 9~14 TPS(평균 65ms/tick, 엔티티 약 700개)여서 18:04 에 view-distance 도 8→7 로 줄였습니다(백업 /root/server.properties.bak-20261207-view8). 이제 view 7, simulation 5 이고 이보다 더 낮추지 않습니다. 남은 해결책은 더 빠른 서버입니다. 12-08 09:16 친구 1명 접속 중 서버가 51초 멈춘 것을 스레드 덤프로 잡았습니다. 서버 스레드가 범블존의 새 청크를 기다렸고, 그 청크의 구조물 생성이 구조물 템플릿마다 데이터 변환(Steam 'n' Rails 의 DataFixTypes 훅 포함)을 거치느라 수십 초 걸렸습니다. 그래서 아무도 없을 때만 Chunky 로 범블존과 언더가든(중심 -512,-1280, 반경 1500)을 미리 만들게 했습니다. /root/pregen-ctl.sh(유닛 pregen-ctl, 로그 /root/pregen-ctl.log)가 30초마다 접속자를 보고 0명이면 chunky continue, 1명 이상이거나 05:40~06:40(백업 시간)이면 chunky pause 합니다. 2026-12-14 00:00 에 스스로 끝납니다. 오버월드(반경 8000), 네더(2000), 트와일라잇(750), 에테르(500), 딥퍼다커(400)는 이전에 이미 미리 만들어져 있었습니다. 그런데 12-08 21:22 의 40초 멈춤은 이미 만들어진 청크를 불러올 때 생겼습니다. 청크의 구조물 정보를 읽으며 구조물 템플릿을 다시 불러와 데이터 변환(Steam 'n' Rails, Brewin' and Chewin' 훅 포함)을 서버 스레드에서 했습니다. ModernFix 의 mixin.perf.dynamic_structure_manager(기본 켜짐)가 템플릿을 soft reference 로만 들고 있어서, GC 가 몇 분마다 돌 때 버려지고 다시 변환되는 것이 원인으로 판단했습니다. 그래서 12-08 23:24 에 config/modernfix-mixins.properties 에 mixin.perf.dynamic_structure_manager=false 를 넣고 재시작했습니다(백업 /root/modernfix-mixins.properties.bak-20261208, 저장소 pack/files/server/config 에도 반영). 템플릿을 한 번 읽으면 서버가 계속 들고 있습니다(바닐라 동작). 2026-12-09 06:14 에 unattended-upgrades 가 libc 를 올린 뒤 needrestart 가 cosmos.service 를 혼자 재시작했습니다(접속자 0명이라 피해 없음). 그래서 /etc/needrestart/conf.d/50-cosmos-no-auto-restart.conf 로 cosmos 와 lag-sampler-week 는 자동 재시작하지 않게 했습니다(setup-vps.sh 에도 반영). 보안 업데이트는 그대로 설치되고, 새 라이브러리는 다음 수동 재시작 때 적용됩니다. 같은 날 snapshot.sh 는 tar 가 "디렉터리 목록만 바뀌었다"(tar: <디렉터리>: file changed as we read it)로만 끝나면 그 압축을 그대로 씁니다. 12-07~12-09 매일 첫 시도가 이 이유로 실패했고 12-09 는 세 번째 시도에서야 성공했기 때문입니다. 파일 내용이 바뀐 경우는 전처럼 다시 시도합니다. 그 뒤 플레이어 주변 크기(약 300청크)를 강제로 불러온 시험에서 25~35ms/tick(한도 50). 렉 원인 기록용으로 /root/lag-sampler-week.sh 가 접속자가 있을 때 5초마다 스레드 덤프를 journal 에 남깁니다(2026-12-14 0시 자동 종료, 최대 4000개, unit lag-sampler-week). 렉이 잦으면 `/srv/cosmos-ops/rcon.sh "neoforge tps"` 수치와 함께 주인에게 보고합니다. 설정을 더 낮추는 것은 주인 승인 뒤에 합니다. 2026-12-13 13:20 에 Contabo 업그레이드(Cloud VPS 8 → Cloud VPS Plus 8, IP·데이터 그대로, 강제 재부팅이었지만 접속자 0명이라 피해 없음)를 했지만 단일 스레드 성능은 7%만 올랐습니다(python 반복 399→374ms, sha256 같음, 호스트 2.0→2.8GHz). 그래서 주인 허락(12-13)으로 13:29 에 simulation-distance 를 5→4 로 줄였습니다(되돌리려면 4→5 후 재시작). 2026-12-21 01:42 에 친구 요청으로 다시 4→5 로 올렸습니다(배가 가까이서만 보이던 문제, 2. 반영 기록 참고). 디스크는 450GB 로 늘어 growpart·resize2fs 로 루트를 435G 로 키웠습니다. 재부팅으로 lag-sampler-week 는 없어졌습니다(pregen-ctl 은 그 전에 끝남). Contabo 에 Performance 급 호스트로 옮길 수 있는지 문의했습니다(티켓 16240635369). 12-14 답변: 도쿄 데이터센터의 호스트는 모두 같은 등급이라 더 빠른 CPU 호스트로 옮길 수 없다고 했습니다. 같은 등급 호스트로의 무중단 이동 제안은 효과가 없어 거절했습니다. 2026-12-14 주간 점검: 12-13 23:44 의 88초 멈춤은 엔드 바깥 섬(대략 x -2000~-1000, z -3600~-3000)에서 새 청크를 만들 때 생겼습니다. 그래서 05:10 에 엔드를 반경 4000(정사각형, 중심 0,0)까지 미리 만들기 시작했고, /root/pregen-ctl-end.sh(유닛 pregen-ctl, 12-21 00:00 종료, 기록 /root/pregen-ctl.log)가 아무도 없을 때만 돌리고, 05:40~08:00(백업과 NAS 업로드)에는 멈춥니다. 12-13 20:38~20:41 의 171초 멈춤은 처음 들어온 플레이어의 접속 직후에 생겼고 새 청크 생성은 아니었습니다. 원인은 아직 모릅니다. 원인을 잡으려고 /root/stall-sampler.sh(유닛 stall-sampler, 12-28 00:00 종료, 기록 /root/stall-sampler.log)가 접속자가 있는데 RCON 이 3초 넘게 답하지 않을 때만 스레드 덤프를 journal 에 남깁니다. 엔드 반경 4000 은 12-14 16:10 에 끝났습니다. 12-15 07:38 에는 Topsynsee 님이 딥퍼다커 Otherside 포탈을 탈 때 서버가 출구 포탈을 찾으며 새 청크를 불러와 최대 12초 밀렸습니다(멈춤 기록 장치의 스레드 덤프: OthersideTeleporter.makePortal → getChunk). Otherside 에는 x -2560~-1537, z -5120~-4097 의 지역 파일 4개만 있었습니다. 그래서 서버가 비는 순간 /root/otherside-pregen-start.sh(유닛 otherside-pregen-start, 12-19 00:00 까지 대기, 기록 /root/otherside-pregen-start.log)가 Otherside 를 중심 (-2048, -4608) 정사각형 반경 1500 으로 미리 만들기 시작하고 pregen-ctl 에 넘깁니다.
- 성능 비교(2026-12-20, 주인 요청): 같은 서버 사본(12-20 06:00 tar)을 mainpc `E:\cosmos-bench`(NVMe, 시험용 사본, 127.0.0.1 에만 열림, 게임 25599, RCON 25597, 측정 뒤 꺼 둠)에서 켜고 VPS 와 같은 순서로 측정했습니다(도구 mainpc `E:\cosmos-bench-tools\mc-bench.py`, VPS `/root/mc-bench.py`, 둘 다 접속자가 있으면 멈춤). VPS → mainpc: 켜기 204초 → 33초, 청크 81개를 한 번에 불러오며 멈춘 시간 12.5초 → 1.3초, 집과 큰 배가 있던 자리 주변 162청크를 불러 둔 상태의 평균 틱 23.9ms → 1.6ms(가장 느린 틱 342ms → 4ms. 배는 이미 (-197, -3744) 근처로 옮겨 가 있어서 배 물리 계산은 이 값에 빠져 있습니다. mainpc 에서 그 배와 주변 81청크를 불러 두면 평균 3.2ms 였고, VPS 에서는 재지 않았습니다), 새 청크 1600개 생성 422초 → 60초, 바이옴 찾기(계산만) 55.6초 → 17.5초. 계산만 하는 일은 약 3배, 청크를 읽고 틱을 도는 실제 부하는 7~15배 빠릅니다. 접속자가 없는 상태의 시험이라 실제 플레이 부하(엔티티 추적, 몹 생성, 청크 전송)는 빠져 있습니다. 이 시험으로 VPS 오버월드 (9000, 9000) 반경 320 에 청크 1600개가 새로 생겼습니다. `/forceload remove all` 이 청크 하나를 남겨서(-61, -184) `forceload query` 로 확인하고 따로 풀었습니다. mainpc 로 옮길지는 주인이 정합니다.
- 보이스챗(UDP 24454): mainpc 때는 바깥 친구들이 음성 인증까지 가지 못했습니다(공유기 UDP 포워딩 없음으로 추정). VPS는 방화벽에 UDP 24454가 열려 있습니다. 친구가 접속한 뒤 `grep "Successfully authenticated" /srv/cosmos/logs/latest.log`로 인증이 되는지 확인합니다.

- 본 서버는 Contabo VPS(Cloud VPS Plus 8(2026-12-13 업그레이드), Tokyo 2, Ubuntu 24.04, 8코어, 메모리 23GB, 디스크 435GB)입니다. mainpc(`C:\cosmos-server`)는 VPS로 옮기기 전까지만 쓰는 임시 서버이고, 옮긴 뒤 주인이 끕니다. 아래 1~3번의 mainpc 내용은 이전 전까지만 유효합니다.
- 접속: minipc에서 `ssh cosmos-vps`(minipc `~/.ssh/config`의 별칭, root, 키 `~/.ssh/cosmos_contabo`). IP는 디스코드나 문서에 쓰지 않습니다. mainpc에도 같은 키와 `cosmos-vps` 별칭이 있어서(2026-12-06) mainpc에서 바로 `ssh cosmos-vps`로 갑니다. Git Bash에서 긴 명령은 `ssh cosmos-vps 'bash -s' < 스크립트.sh`.
- VPS 구성(server/vps/setup-vps.sh가 만듦):
  - 서버 폴더 `/srv/cosmos`(계정 mc), systemd 서비스 `cosmos`(종료되면 30초 뒤 다시 켬, Java 21, ZGC, 최대 16GB. 2026-12-07 주인이 VPS에 다른 서비스를 올리지 않기로 해서 10GB에서 올림). 켜기 `systemctl enable --now cosmos`, 재시작 `systemctl restart cosmos`, 끄기 `systemctl stop cosmos`.
  - 운영 스크립트 `/srv/cosmos-ops/`: `watchdog.sh`(timer `cosmos-watchdog.timer`가 10분마다 실행. mainpc의 server-watchdog.ps1과 같은 일: 꺼진 서버 켜기, 멈춘 서버 재시작, 접속자가 있으면 Chunky 멈춤, 백업이 끊겨 꺼진 저장 되살리기. 기록 `/srv/cosmos/watchdog.log`, 실행 표시 `/srv/cosmos/.watchdog-last-run`), `kick-afk.sh`(잠수 확인, 종료 코드는 kick-afk.ps1과 같음), `snapshot.sh`(백업 tar를 `/srv/backup-stage`에 만듦), `rcon.py`.
  - 서비스가 disabled 상태면 감시 스크립트도 서버를 켜지 않습니다. 이전하는 날 전까지는 disabled로 둡니다.
  - NAS 백업(2026-12-06 주인 요청): `push-nas.sh`가 `/srv/backup-stage`의 가장 최근 `cosmos-server-YYYYMMDD-HHMMSS.tar`와 `.sha256`을 집 NAS(ipTIME NAS4dual)의 WebDAV 폴더 `cosmos-mc`로 올립니다. timer `cosmos-nas-push.timer`, 매일 07:10 전후. `.partial`로 올리고 크기를 확인한 뒤 이름을 바꾸며, NAS에는 이 이름 형식의 최근 3개에 더해 최근 4주의 주마다 1개, 최근 3달의 달마다 1개를 남깁니다(2026-12-07 주인 결정, 겹쳐서 보통 7~10개, 약 2달 전까지 복원 가능). 결과는 `/srv/backup-stage/nas-push-status.json`.
    - 로그인 정보와 주소는 VPS의 `/root/.config/cosmos-nas/`(권한 0600)에만 있고, 출력하거나 복사하지 않습니다. 바꿀 때는 주인이 `/srv/cosmos-ops/set-nas-password.sh admin`을 직접 실행합니다. NAS 주소는 공개 저장소와 디스코드에 쓰지 않습니다.
    - NAS는 외부 접속을 한국과 VPS IP만 허용합니다. 공유기 포트포워드(외부 28080 → NAS 80)로 열려 있습니다. NAS, 공유기 설정과 `/root/.config/cosmos-nas`는 주인에게 묻고 바꿉니다.
    - `push-nas.sh`는 snapshot.sh가 만드는 이름과 위치에 기댑니다. 둘 중 하나를 바꾸면 다른 쪽도 맞춥니다.
    - 백업 tar는 VPS가 스스로 만듭니다: timer `cosmos-snapshot.timer`가 매일 06:00에 snapshot.sh를 실행합니다(서비스 `cosmos`가 enabled일 때만, 대기 상태에서는 건너뜀). minipc가 꺼져 있어도 06:00 백업과 07:10 NAS 업로드가 돕니다. `nas-push-status.json`의 archive 날짜가 하루 넘게 그대로면 보고합니다.
    - minipc의 예약 작업(S4U)과 SSH 세션은 NAS 공유 폴더에 접근하지 못합니다(저장된 자격 증명을 못 씀). 그래서 NAS 복사는 VPS가 직접 합니다. minipc 백업 결과의 `"nas":"unavailable"`은 정상입니다.
  - 방화벽: 22, 25565(TCP/UDP), 24454(UDP)만 열려 있습니다. RCON 25598은 VPS 안에서만 씁니다.
  - 시간대는 한국 시간입니다. 주인이 VPS에 다른 서비스도 올릴 예정이니 마크 서버 메모리를 더 올리지 않습니다.
- 이전 순서(주인이 "옮겨"라고 하면 주인의 Claude 세션이 mainpc에서 진행합니다. Iris가 하는 일이 아닙니다):
  1~3. mainpc Git Bash에서 `bash server/migrate/run-migration.sh`. 먼저 `--check`로 연결을 확인합니다. 이 스크립트가 차례로 합니다:
     - mainpc 관리자 셸로 `server/migrate/mainpc-pack.ps1` 실행. 관리자 셸은 mainpc가 자기 자신에게 SSH로 로그인해서 얻습니다(키 `~/.ssh/mainpc_self`, 2026-12-07 주인이 `C:\ProgramData\ssh\administrators_authorized_keys`에 등록). 이 로그인이 안 되면 예전처럼 minipc를 거쳐 들어갑니다. 하는 일: 접속자가 있으면 kick-afk.ps1(활동 중인 사람이 있으면 아무것도 바꾸지 않고 멈춤), 백업 잠금, `NO_AUTOSTART`, server-stop.ps1, `C:\cosmos-migrate\cosmos-migrate-<시각>.tar`(snapshot.ps1 제외 목록에 jdk와 NO_AUTOSTART를 더 뺌, 약 6GB)와 `.sha256`.
     - mainpc에서 VPS `/srv/migrate/`로 바로 scp(mainpc `~/.ssh/config`의 `cosmos-vps` 별칭). 2026-12-06 측정 약 5.5MB/s라 18분 안팎입니다.
     - VPS `/srv/cosmos-ops/migrate-in.sh`: 해시 확인, 서비스 끄기, 새 폴더에 풀기, 예전 `/srv/cosmos`는 `/srv/cosmos-before-<시각>`으로 남김, 권한, `systemctl enable --now cosmos`, `Done (`, 퀘스트 수, `list`까지 확인하고 `MIGRATE_IN={...}`를 출력합니다. 2026-12-06 리허설(`--rehearsal`)에서 기동까지 186초였습니다.
  4. Cloudflare(주인 계정, 주인 브라우저에서 로그인된 대시보드): DNS의 `mc` 기록(지금 CNAME `stellaris.kro.kr`, DNS only)을 지우고, 같은 이름의 A 기록을 VPS IP로, 프록시 끔(DNS only)으로 만듭니다. 그 뒤 `python server/migrate/mcping.py mc.dalbitnest.com`으로 새 서버가 답하는지 봅니다(출력의 주소는 VPS IP이니 옮겨 적지 않습니다). 친구 PC의 DNS 캐시 때문에 몇 분 동안은 옛 주소로 갈 수 있습니다.
  5. 백업은 VPS가 혼자 합니다(06:00 tar, 07:10 NAS 업로드). minipc의 예약 작업 "COSMOS Minecraft offsite backup"은 주인 결정(2026-12-06)에 따라 지웁니다. offsite-backup.ps1의 linux 모드(`"serverKind": "linux"`, `"mainHost": "cosmos-vps"`)는 필요할 때 VPS 백업을 minipc로 손으로 받아 오는 용도로만 남깁니다.
  6. Iris 작업(점검, 퀘스트 반영)을 VPS 기준으로 바꿉니다: minipc에서 `python C:\cosmos-mc\iris\swap-to-vps.py`. 미리 만들어 둔 VPS용 지시문(`mc-*.vps.md`)을 `mc-*.md`로 바꾸고(이전 것은 `.mainpc.md`로 남김), 대기 중인 매일, 주간 예약의 message도 바꿉니다. 이전 뒤 Iris는 아래 0-2를 따릅니다. 저장소 작업과 푸시는 2026-12-06부터 이미 minipc의 `C:\cosmos-mc\cosmos-modpack`에서 하므로 바꿀 것이 없습니다(IRIS_PROMPT 2번). mainpc의 배포 키(GitHub 저장소 Deploy keys의 "mainpc push (Iris over SSH)")는 주인에게 알리고 지웁니다.
  7. mainpc는 NO_AUTOSTART를 둔 채로 주인이 끌 때까지 그대로 둡니다.
  8. 일주일 동안 문제가 없으면 VPS의 `/srv/cosmos-before-*`와 `/srv/migrate/`, mainpc의 `C:\cosmos-migrate`를 지웁니다. mainpc를 계속 켜 둘 경우에만 `administrators_authorized_keys`의 `mainpc self admin login` 줄을 빼 달라고 주인에게 말합니다(관리자 권한 필요).

## 0-2. 이전 뒤 VPS 운영 (Iris용)

이전이 끝나면(VPS 서비스 `cosmos`가 enabled, mainpc에 NO_AUTOSTART) 아래 1~3번과 5번의 mainpc 명령은 이 표의 VPS 명령으로 바꿔 읽습니다. 규칙(접속자 0명일 때만, `ftbquests reload` 금지, 비밀 정보 공개 금지)은 같습니다.

- 접속: minipc에서 `ssh cosmos-vps`(root, bash). 한 줄 명령은 `ssh cosmos-vps "명령"`. 여러 줄은 minipc에서 .sh 파일을 만들어(줄 끝 LF) `scp 파일 cosmos-vps:/tmp/`로 보낸 뒤 `ssh cosmos-vps "bash /tmp/파일; rm /tmp/파일"`로 실행합니다. PowerShell에는 `<` 입력 연결이 없습니다.

| 할 일 | mainpc(이전 전) | VPS(이전 뒤) |
|---|---|---|
| 콘솔 명령(접속자 확인 등) | 0번의 rcon.py | `/srv/cosmos-ops/rcon.sh list` (여러 개: `rcon.sh list "chunky progress"`) |
| 잠수자 내보내기 | `C:\cosmos-server\kick-afk.ps1` | `/srv/cosmos-ops/kick-afk.sh` (종료 코드 같음: 0 비었음, 1 활동 중, 2 RCON 실패) |
| 서버 끄기(파일 교체용) | NO_AUTOSTART, server-stop.ps1 | `touch /srv/cosmos/NO_AUTOSTART && systemctl stop cosmos` 뒤 `systemctl is-active cosmos`가 inactive인지 확인(저장 끝날 때까지 최대 3분 기다림) |
| 다시 켜기 | NO_AUTOSTART 지우기, schtasks /run | `rm /srv/cosmos/NO_AUTOSTART && systemctl start cosmos` |
| 재시작만 | (해당 없음) | `systemctl restart cosmos` (게임 안의 /stop도 30초 뒤 다시 켜짐) |
| 포트 확인 | Get-NetTCPConnection | `ss -ltn 'sport = :25565'` 에 LISTEN이 있는지 |
| 서버 로그 | `C:\cosmos-server\logs\latest.log`, `logs\gc.log` | `/srv/cosmos/logs/latest.log`, `/srv/cosmos/logs/gc.log`, 서비스 기록 `journalctl -u cosmos --since "1 day ago"` |
| 감시 기록 | `C:\cosmos-server\watchdog.log`, `.watchdog-last-run` | `/srv/cosmos/watchdog.log`, `/srv/cosmos/.watchdog-last-run` (timer `cosmos-watchdog.timer`, 10분마다) |
| 매일 백업 | minipc `backup-status.json` | VPS 06:00 `/srv/backup-stage/cosmos-server-*.tar`(최근 2개), NAS 업로드 결과 `/srv/backup-stage/nas-push-status.json` |
| 남은 공간 | C: | `df -h /` (VPS 디스크 435GB, 2026-12-13 업그레이드 뒤) |
| 반경 밖 지역 파일 수(2-2) | PowerShell 식 | `/srv/cosmos-ops/count-outside.sh <현재 반경>` |
| 콘솔 출력 파일 정리 | console-hidden.log 이름 바꾸기 | 하지 않음(journald가 정리) |

- 파일 교체(퀘스트 반영): 저장소(minipc `C:\cosmos-mc\cosmos-modpack`)의 폴더를 VPS 임시 폴더로 보낸 뒤 서버가 꺼진 상태에서 덮어씁니다.
  1. `scp -r C:\cosmos-mc\cosmos-modpack\pack\files\both\config\ftbquests\quests cosmos-vps:/tmp/quests-new`
  2. 위 표대로 끄기(접속자 0명 확인 뒤).
  3. `ssh cosmos-vps "rsync -a /tmp/quests-new/ /srv/cosmos/config/ftbquests/quests/ && chown -R mc:mc /srv/cosmos/config && rm -rf /tmp/quests-new"`. `--delete`는 쓰지 않습니다.
  4. 켜기, latest.log에서 `Loaded ... quests` 숫자와 오류 확인. 서버 전용 파일(pack/files/server)도 같은 방법으로 `/srv/cosmos/` 아래 같은 경로에 둡니다. 파일을 바꾼 뒤에는 꼭 `chown -R mc:mc`를 합니다(root 소유로 두면 서버가 그 파일을 고치지 못합니다).
- 사전 생성 2-2의 공간 확인: VPS `df`의 남은 공간이 예상 백업 크기 × 4(백업 2개와 압축 중 사본)보다 커야 합니다. minipc 공간은 보지 않습니다.
- 3-1 장애 대응의 "계속 켜졌다 꺼짐"은 `journalctl -u cosmos`에서 `Started cosmos` 횟수로 봅니다. 월드 복원은 주인 승인 뒤, `/srv/backup-stage`의 tar로 migrate-in.sh(서버를 켬)를 씁니다.

## 0. 자주 쓰는 명령 (mainpc, PowerShell)

- RCON 명령 보내기(예: 접속자 확인):
  ```powershell
  $env:RCON_PASSWORD = ((Select-String '^rcon.password=' C:\cosmos-server\server.properties).Line -split '=', 2)[1]
  python C:\cosmos-server\backup-tools\tools\rcon.py list
  ```
  여러 명령을 한 번에 보낼 수 있습니다: `python ...\rcon.py list "chunky progress"`. 응답은 `list -> There are 0 of a max of 20 players online` 형태입니다.
- 서버 켜기와 끄기는 관리자 권한 셸에서만 합니다(아래 1번). Iris가 `ssh mainpc`로 들어간 셸은 관리자 계정이라 관리자 권한입니다. 처음 한 번 `([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole('Administrators')`가 True인지 확인합니다.

## 1. 지금 상태 (2026-12-06)

- 서버: 집 PC(mainpc)의 `C:\cosmos-server`에서 돌아갑니다. Windows, 포트 25565, RCON 127.0.0.1:25598(비밀번호는 server.properties의 rcon.password).
  예전 위치(Claude 세션 폴더의 testserver)는 옮기기 전 사본입니다. MOVED.txt가 있고 시작 스크립트 이름을 바꿔 두었으니 쓰지 않습니다.
- 자동 시작과 감시: 예약 작업 `cosmos-server`(SYSTEM 계정)가 부팅 1분 뒤와 10분마다 `server-watchdog.ps1`을 실행합니다. 로그인하지 않아도 됩니다. 이 스크립트가 하는 일:
  1. 서버가 꺼져 있으면 켭니다.
  2. 백업이 저장을 꺼 둔 채 중간에 죽었으면(`.save-off-marker`가 20분 넘게 남음) 저장을 다시 켜고, 멈춰 둔 Chunky를 이어 줍니다.
  3. 포트는 열려 있는데 RCON이 3번 연속(약 30분) 답하지 않으면 서버가 멈춘 것으로 보고 java를 끕니다. 재시작 루프가 10초 뒤 다시 켭니다. 이 서버는 `max-tick-time=-1`이라 마인크래프트 자체 감시가 꺼져 있어서 이 장치가 대신합니다.
  4. 사전 생성(Chunky)은 아무도 없을 때만 돌게 합니다. 접속자가 있으면 `chunky pause`, 모두 나가면 `chunky continue`를 보냅니다(멈춘 표시 파일 `.chunky-paused-for-players`). 백업 중이거나 백업 표시 파일이 남아 있으면 백업 쪽이 Chunky를 다루므로 건드리지 않습니다. 사람이 들어온 뒤 최대 10분은 계속 돌 수 있습니다.
  - 한 일은 모두 `C:\cosmos-server\watchdog.log`에 남습니다. 꺼진 서버를 켠 일은 `server was not running; starting it`으로 남습니다(재시작 루프가 다시 켜는 중일 때는 남기지 않습니다). 파일 첫 줄은 `watchdog log created`이고, 그 뒤 줄이 없으면 아직 아무 일도 없었다는 뜻입니다. 점검 때 이 파일을 봅니다. 스크립트 오류도 `watchdog error at line ...`으로 남습니다.
  - 감시 작업은 실행할 때마다 `C:\cosmos-server\.watchdog-last-run`에 시각을 적습니다(관리자 권한 없이는 예약 작업 결과를 볼 수 없어서 넣음). 이 시각이 30분보다 오래됐으면 감시 작업이 돌지 않는 것이니 보고합니다.
  - 서버를 일부러 꺼 둘 때(점검)는 먼저 `C:\cosmos-server\NO_AUTOSTART` 파일을 만들고, 끝나면 지웁니다. 이 파일이 있으면 위 네 가지를 모두 하지 않습니다.
  - 서버 프로세스가 SYSTEM으로 돌기 때문에 `server-start.ps1`, `server-stop.ps1`, `schtasks /run /tn cosmos-server`는 관리자 권한 셸에서만 됩니다. 관리자 권한이 아니면 두 스크립트는 안내만 하고 멈춥니다.
  - `server-stop.ps1`은 재시작 루프를 끝내고 `stop`을 보낸 뒤, 서버 java가 완전히 끝날 때까지 최대 5분 기다립니다(포트는 저장이 끝나기 몇 초 전에 닫히므로 포트만 보지 않습니다). "서버가 꺼졌습니다."가 나온 뒤에만 파일을 바꿉니다.
  - 방화벽: `cosmos-server java TCP/UDP` 규칙이 C:\cosmos-server\jdk\bin\java.exe를 허용합니다. 게임 포트(TCP 25565, UDP 25565와 24454)만 엽니다(2026-12-06 적용, minipc에서 25565 열림과 RCON 25598 막힘 확인). RCON은 mainpc 안에서만 씁니다(`ssh mainpc` 뒤 127.0.0.1).
  - Java 설정: `C:\cosmos-server\user_jvm_args.txt`(저장소에 없음). 2026-12-06부터 최대 메모리 16GB, ZGC(서버를 멈추지 않고 메모리 정리), 메모리 정리 기록 `logs\gc.log`입니다. 이전 설정(10GB, 기본 방식)은 `user_jvm_args.txt.bak-20261206`. 이 PC에서 서버 말고 다른 곳이 약 30GB를 쓰므로 20GB를 넘기지 않습니다. latest.log에 `Can't keep up`이 잦으면 같은 시각의 gc.log에 `Allocation Stall (`로 시작하는 줄이나 수십 ms 넘는 `Pause`가 있는지 보고 보고합니다(`Allocation Stalls: 0 0 0 0` 같은 통계 줄은 정상입니다). 2026-12-06 재시작 직후 실제 사용량은 1.7~2.4GB였습니다.
- 친구 접속 주소: `mc.dalbitnest.com`(팩 1.1.17부터 pack/pack.json의 `"server"`). 2026-12-07부터 Cloudflare A 기록으로 VPS IP를 가리키고, 프록시는 끔(DNS only)입니다(그 전에는 CNAME으로 집 회선의 내도메인.한국 주소 `stellaris.kro.kr`를 가리킴. 그 주소는 지금 마크 서버와 무관). 서버를 옮길 때는 이 DNS 기록만 바꾸면 되고 런처 배포가 필요 없습니다.
- 새 호스팅: Contabo VPS 8(24GB RAM, Ubuntu)을 주문했고 본인 확인 대기 중입니다. 개통되면 IP와 root 비밀번호가 주인 메일로 옵니다.
- 도메인: dalbitnest.com(Cloudflare, 주인 계정). Iris에게는 Cloudflare 권한이 없습니다.
- 저장소의 `server/server-sync.ps1`은 쓰지 않습니다. 서버를 켤 때마다 GitHub에서 모드를 맞추는 예전 방식이라, 주인 없이 자동으로 돌면 위험해서 뺐습니다.

## 2. 반영 기록과 서버 파일 바꾸는 순서

- 2026-12-06 05:28: 팩 1.1.14~1.1.16의 서버 쪽 변경을 반영하고 main에 푸시했습니다(deploy-pending.ps1).
  쓰레기 칸(TrashSlot), 퀘스트 27장 408개, 철 이상 코인 주조 금지, 사망 모드 1.0.6(경험치 절반), 스킬트리 데이터팩.
  문제가 생기면: mods-removed 폴더의 cosmos-death-1.0.2.jar를 mods로 되돌리고 cosmos-death-1.0.6.jar와 trashslot jar를 빼면 이전 상태입니다.
- 2026-12-06 08:17: 서버 상점을 넣고 `/lcterminal` 명령을 켰습니다(서버 재시작). 이전 설정 사본은 `config\lightmanscurrency\PersistentTraders.json.bak-20261206`, `config\lightmanscurrency-server.txt.bak-20261206`.
- 2026-12-06 08:33: Chunky 사전 생성을 오버월드 반경 8000(중심 0,0), 네더 반경 2000으로 시작했습니다(2-2). 서버가 재시작되어도 이어서 돕니다(continueOnRestart=true). 로그가 넘치지 않게 silent=true입니다.
- 2026-12-06 10시쯤: SimpleBackups를 하루 한 번 전체 백업과 3시간마다 바뀐 파일만 백업하는 방식으로 바꿨습니다(3번). 이전 설정 사본은 `config\simplebackups-common.toml.bak-20261206`.
- 2026-12-06 11시쯤(팩 1.1.18): 몹 코인 드롭을 끄고(`lightmanscurrency-common.txt`의 `[loot.entities] enabled=false`), 구조물 상자 코인은 1~2단계(구리, 철)만 남겼습니다. 퀘스트 설명을 고치고 상점 안내를 넣었습니다(글만 바뀜, 퀘스트 ID 그대로). 상점 엔더 진주 4개를 구리 100으로 올렸습니다.
- 2026-12-06 낮(팩 1.1.20): 잡화점에 고가 상품(구리 1천~1만, 불사의 토템과 마법이 부여된 황금 사과는 하루 1개)을 추가했습니다. 첫날부터 플레이어가 구리 2천~7만 5천어치 코인을 들고 있어서 쓸 곳을 만든 것입니다. 보스 처치 수, ATM 환전, 파티 처치 판정 퀘스트 문구를 고쳤습니다(글만 바뀜). server-stop.ps1이 java 종료까지 기다리고, 감시 스크립트가 서버를 켠 일을 기록합니다.
- 2026-12-06 저녁(팩 1.1.21): 오래 접속할 이유를 늘리려고 퀘스트 24개를 추가했습니다(408개에서 432개). 서버 연대기에 플레이 시간 기록 9단계(5, 10, 50, 150, 200, 250, 400, 600, 800시간)와 장기 기록 단계(낚시, 비행, 항해, 번식, 처치, 구조물 상자), 관문 300판, 현상금 게시판의 주간 합동 의뢰, 공동 프로젝트의 30일 정기 보급입니다. 이레 의뢰 6개의 보상 일부를 코인에서 인장, 보석 가루, 전설 상자로 바꿨습니다. 극복의 증표(생명의 그릇 20개, 스태미나의 그릇 10개 상한)와 스킬 포인트(나무가 몇 주 안에 다 참)는 반복 보상이나 후반 기록에 넣지 않았습니다. 기존 퀘스트 ID는 그대로입니다.
- 2026-12-06 저녁(서버 전용): 사망 모드 cosmos-death 1.0.7. Lightman's Currency가 에메랄드와 에메랄드 블록을 화폐 체인으로 다뤄서, 사망 패널티가 들고 있던 에메랄드도 20%씩 없애고 있었습니다(로그의 `coins ... + 14E`). 코인만 깎도록 고쳤습니다. 이전 jar는 `mods-removed\cosmos-death-1.0.6.jar`이고, 문제가 생기면 1.0.7을 빼고 이것을 mods로 되돌립니다. 반영 뒤 첫 사망 로그(`Death penalty for ...`)에 `E`가 없어야 합니다.
- 2026-12-12(서버 전용, 팩 1.1.22): 렉 보정 모드 cosmos-perf 1.0.0(소스 `server-mods/cosmos-perf`, jar `pack/files/server/mods/cosmos-perf-1.0.0.jar`). 손에 든 지도(`MapItem.update`)와 Tide 2.1.1 의 주변 블록 검사(`FishingInfoManager.scanForNearbyInformationalBlocks`)가 아직 다 불러오지 않은 청크를 서버 스레드에서 불러오며 기다리던 것을, 이미 불러온 청크만 읽게 바꿨습니다(`getChunkNow`, 안 불러온 곳은 지도는 건너뛰고 Tide 는 공기로 봄). 12-07~12-09 멈춤 표본 146개 중 29개가 이 두 곳이었습니다. mainpc 의 시험 서버(새 월드)에서 두 곳에 보정이 들어간 것을 바이트코드로 확인했습니다. 빌드는 `build.sh <서버 폴더> <JDK 21 bin>`(mainpc 의 C:\cosmos-server\jdk 사용, VPS 에는 javac 가 없음). Tide 를 바꾸면 대상 메서드가 그대로인지 확인합니다(바뀌면 그 클래스가 처음 쓰일 때 Mixin 오류가 납니다). 실서버에는 접속자 0명일 때 /root/cosmos-perf-deploy.sh(유닛 cosmos-perf-deploy, 2026-12-14 12:00 까지 대기, 로그 /root/cosmos-perf-deploy.log)가 넣고, 켜지지 않으면 jar 를 빼고 되돌립니다. 문제가 생기면 mods 에서 cosmos-perf-1.0.0.jar 를 빼고 재시작합니다.
- 2026-12-13(서버 설정만): Contabo 업그레이드 뒤에도 CPU 가 거의 그대로여서 주인 허락으로 server.properties 의 simulation-distance 5→4(view-distance 7 그대로), 디스크 435G. 자세한 내용은 0-1 의 성능 항목.
- 2026-12-20(서버 전용, 팩 1.1.23): 친구(Topsynsee) 요청으로 Sable 수정 모드 `Create-Aeronautics:Compatibility + Bug fixes`(Modrinth cacb, 파일 fuck-sable-1.8.0.jar, Sable 2.0.6 대응) 추가. Sable 이 자체로 선언한 비호환(Sodium 0.8.12 미만, ScalableLux, Sable Companion 1.6 초과)은 우리 팩에 해당 없고, Leaves Be Gone 충돌은 우리가 쓰는 21.1.1 에서 고쳐져 있음. 이 모드는 서버를 죽이거나 멈추게 하는 Sable 문제를 막는 수정 모음이고(Rust 패닉, 저장 파일 손상, 이상한 엔티티 검색과 긴 레이캐스트로 인한 멈춤, 전용 서버에서의 Aeronautics 증기 배출구와 Simulated 타자기 충돌, Carry On 으로 배 위에 놓을 때 공허로 떨어짐 등), 설정은 서버 `config/fucksable/config.json`(저장소 pack/files/server 에도 있음). 한 구조물의 블록 수를 8192 로 막는 `sublevel-volume-limit` 은 이미 있는 큰 구조물(약 96x129x32)을 해치지 않게 끄고, 저장 방식을 바꾸는 `async-save`, 실험 기능 `world-height-override`, 장난 기능 `fuck-op-player`, 버그 활용 수정 `aeronautics-slime-bearfix`, ScalableLux 관련 둘은 끔. 자동 업데이트는 꺼져 있고 시작 때 GitHub 에서 새 버전 여부만 봄. `/fucksable` 명령으로 항목별 켜고 끔. 문제가 생기면 mods 에서 fuck-sable-1.8.0.jar 를 빼고 재시작합니다. 같은 날 `sable storage find_all_sub_levels` 로 본 물리 구조물은 오버월드 4개뿐이고 가장 큰 것은 중심 약 (-913, 186, -2957), 크기 약 96x129x32 입니다.
- 2026-12-20(팩 1.1.24, 클라이언트와 서버 모두): 친구 요청으로 `Waystones: Sable (Create Aeronautics Addon)` 2.0.0-SNAPSHOT(Modrinth waystones-sable, 파일 waystonessable-2.0.0-SNAPSHOT.jar) 추가. 배(Sable 서브레벨) 위의 전송석으로 순간이동, 거리 계산, 조립과 해체 때 전송석 유지가 되게 합니다. 안정판 1.0.7 은 Waystones 21.1.39 와 Sable 2.0.3 기준으로 만들어졌고, 2.0.0-SNAPSHOT(베타)은 우리가 쓰는 Waystones 21.1.46 이상과 Sable 2.0.6 이상을 요구해서 이것을 고정 버전으로 넣었습니다(pack.py 는 안정판만 고르므로 mods.json 에 versionId 를 직접 고정). 배 위 전송석이 "목적지가 세계 밖" 이라고 나오는 문제(GitHub WaystonesSable #13)는 이 베타에서 고쳐졌는지 확인되지 않았습니다. 문제가 생기면 팩과 서버 mods 에서 빼고 재시작합니다.
- 2026-12-20(서버 설정만, 주인 허락): SimpleBackups 의 maxDiskSize 를 15GB 에서 60GB 로 올리고 접속자 0명일 때 재시작했습니다(이전 설정 사본 /root/simplebackups-common.toml.bak-20261220). 15GB 에는 전체 백업(약 14.3GB)이 하나만 들어가서 새 전체 백업이 생기면 이전 전체 백업이 바로 지워졌고, 그 사이의 3시간 간격 백업은 바탕이 없어져 복구에 쓸 수 없었습니다. 이제 전체 백업이 3개쯤 남습니다(디스크 435G 중 87G 사용). 저장소 pack/files/server/config 의 사본도 서버와 같게 맞췄습니다(12-06 에 바꾼 MODIFIED_SINCE_FULL, 하루 한 번 전체, 24개가 저장소에는 빠져 있었음). 같은 날 오래된 백업이 지워지는 것도 확인했습니다. VPS 는 최신 2개, NAS 는 12-12~12-20 에 올린 9개 중 규칙대로 12-13·12-18·12-19·12-20 만 남았고, SimpleBackups 는 지울 때 로그에 `Successfully deleted` 를 남깁니다. NAS 업로드 스크립트는 지운 파일을 기록하지 않습니다(주인 판단으로 그대로 둠).
- 2026-12-20(팩 1.1.25, 클라이언트 전용): 친구(Topsynsee) 요청으로 `Contraption Lights` 1.6.2(Modrinth contraption-lights) 추가. Create 장치와 Sable 부분 레벨(배)에 단 빛이 이미 있는 LambDynamicLights 로 함께 움직입니다. 서버에는 넣지 않았습니다. 네트워크 메시지가 선택 사항이고 등록하는 것은 Veil 클라이언트 레지스트리뿐이라 서버에 없어도 접속됩니다. 서버에 넣어 실제 빛 블록을 놓는 모드는 VPS 부하 때문에 쓰지 않습니다. pack.json forceSide 에 client 로 고정했고, 색 있는 빛(enableColoredLight)은 기본으로 꺼져 있습니다. 문제가 생기면 `python tools/pack.py remove contraption-lights` 후 푸시합니다.
- 2026-12-21(팩 1.1.26): 친구(Topsynsee) 요청으로 Create: Connected 1.3.4, Create Crafts & Additions 1.7.2, Create Aeronautics and Connected Fluid Vessel Compatability 1.0.0, Create Additions - Sable Compat 0.1.13(베타라 mods.json 에 versionId 고정, 필요한 sablecompanion 1.6.0 은 Sable 안에 들어 있음) 추가. 판단으로 Create: Crafts & Additions and Aeronautics Compat 1.0.0(서버 전용, 도킹 커넥터 전력 전달), Create Aeronautics: Compatibility 1.1.3(Etched, Storage Drawers, 조립 보조), Jade Sable Compat 1.3.0(클라이언트 전용)도 추가. 넣기 전에 모든 mixin 대상이 우리 버전에 있는지 확인했고, mainpc 시험 사본(`E:\cosmos-bench`)에서 켜서 큰 배를 불러 봤습니다. 실서버 시작 오류는 Create: Connected 의 Dye Depot 전리품 표 16개만 늘었습니다(그 모드가 없어서 나는 무해한 오류). 뺀 것: Ars Sable(Modrinth 의존성이 없는 프로젝트를 가리켜 pack.py 가 받지 못하고 아직 개발 중), Carry On + Aeronautics Compat(Sable 2.0 이전판이고 cacb 의 carryon-compat 과 겹침), Sable Assembly Fix(내려받기가 적고 Create Aeronautics: Compatibility 와 같은 곳을 고침). 문제가 생기면 해당 jar 를 서버 mods 에서 빼고 `python tools/pack.py remove <id>` 후 푸시합니다. 그 모드의 블록은 모드를 빼면 사라집니다.
- 2026-12-21 01:42(서버 설정만): 친구(Topsynsee)가 배에서 조금만 멀어져도 배가 안 보인다고 알려 와서 simulation-distance 를 4→5 로 올리고 재시작했습니다(백업 /root/server.properties.bak-20261221-sim4). Sable 은 플레이어의 시뮬레이션 거리(블록 틱 범위) 안에 있는 배만 서버에 불러옵니다(SubLevelHoldingChunk.canLoadSubLevel → PhysicsChunkTicketManager.isChunkLoadedEnough = DistanceManager.inBlockTickingRange, javap 로 확인). sable-common.toml 의 sub_level_tracking_range(320)는 이미 불러온 배를 보내는 거리라 상관없습니다. 그래서 4 에서는 배 한가운데에서 약 70칸, 5 면 약 80칸, 6 이면 약 100칸까지 보입니다. 계산 범위는 5 가 4 의 약 1.5배, 6 이 약 2배입니다. 친구가 5 를 골랐고, 부족하면 6, 렉이 심하면 4 로 되돌립니다. 멀리서도 배를 보이게 하는 Separate Sable Render Distance 는 Distant Horizons 같은 원거리 지형 모드가 꼭 있어야 하고 Sable 추적을 다시 써서 넣지 않았습니다.
- 주의(2026-12-20 조사): Sable 2.0.6 은 Sodium 0.8.12-alpha.2~0.8.13 에서만 켜집니다(Sodium 0.8.14 이상은 Sable 안의 Veil 4.3.2 와 맞지 않아 클라이언트가 시작되지 않음, sable #1709). Sable 2.0.7 이 나오기 전에는 Sodium(지금 0.8.13)과 Iris(1.8.14-beta.1)를 올리지 않습니다. 2.0.7 이 나오면 모든 클라이언트의 Sodium 이 0.8.14-beta.3 이상이어야 합니다. 그 밖에 알려진 Aeronautics 문제: Open Parties and Claims 는 Aeronautics 를 지원하지 않음(자기 땅에서 조립기 사용 불가, 배 드릴이 남의 땅을 부숨), Entity Culling 때문에 움직이는 배 위의 플레이어가 안 보일 수 있음, Carry On 으로 플레이어를 들고 배에 오르면 서버가 멈출 수 있음(pickupPlayers=false 권장, 아직 바꾸지 않음), Sophisticated Storage 와 MineColonies 선반, Farmer's Delight 냄비는 조립할 때 아이템이 복사될 수 있음.
- 퀘스트 글 파일만 바꿀 때 주의: 서버가 꺼지면서 퀘스트 파일을 다시 저장할 수 있으니, 파일 교체는 서버가 완전히 꺼진 뒤에 합니다(아래 순서의 3번 뒤).
- 앞으로 서버 파일을 바꿀 때 순서:
  1. 0번 명령으로 `list`를 보내 접속자 0명 확인. 접속자가 있으면 `powershell -NoProfile -ExecutionPolicy Bypass -File C:\cosmos-server\kick-afk.ps1`을 실행합니다. 모두 15분 넘게 움직이지 않았으면(위치와 시선이 그대로) 1분 경고 뒤 내보내고 종료 코드 0을 내니 바로 2번으로 갑니다. 1이면 누군가 활동 중이니 미룹니다(최대 약 17분 걸림). 내보낸 사람이 곧바로 다시 들어올 수 있으니 3번 직전에 `list`를 한 번 더 봅니다.
  2. `New-Item C:\cosmos-server\NO_AUTOSTART`
  3. 관리자 셸에서 `powershell -NoProfile -ExecutionPolicy Bypass -File C:\cosmos-server\server-stop.ps1`, "서버가 꺼졌습니다." 확인. 5분이 지나도 안 꺼지면 멈추고 보고합니다.
  4. 파일 교체
  5. `Remove-Item C:\cosmos-server\NO_AUTOSTART`
  6. `schtasks /run /tn cosmos-server`(관리자 셸) 또는 10분 기다림
  7. `C:\cosmos-server\logs\latest.log`에서 확인합니다.
     - `Loaded 9 chapter groups, 27 chapters, 408 quests` 같은 줄(숫자는 그때그때 다름)
     - `puffish_skills`가 들어 있고 `loaded successfully`로 끝나는 줄. 데이터팩 파일 하나만 틀려도 스킬트리 전체가 안 뜹니다.
- 서버에서 정상 동작을 확인한 뒤에만 main에 푸시합니다. 서버보다 먼저 main에 올리면 친구들 접속이 어긋날 수 있습니다.

## 2-1. 서버 상점 (Lightman's Currency 영구 상점)

- 상품과 가격 변경은 주인 승인 뒤에만 합니다. Iris는 이상한 점(너무 싸서 돈이 쏟아지는 거래 등)을 보고만 합니다.
- 원본: 저장소 `tools/gen_shop.py`. 상품, 개수, 가격(구리 코인 단위), 하루 제한을 이 파일에서 고칩니다. 결과 파일을 손으로 고치지 않습니다.
- 만들기: `python tools/gen_shop.py C:\cosmos-server\config\lightmanscurrency\PersistentTraders.json`
- 반영: 2번 순서대로 서버를 재시작합니다(`lcconfig reload`도 있지만 동작을 확인하지 않았으니 재시작을 씁니다). 로그에 `Successfully loaded persistent trader 'cosmos_general'`, `'cosmos_buyer'`가 나와야 하고 `Error parsing item trade`가 없어야 합니다.
- 상점 ID(cosmos_general, cosmos_buyer)는 바꾸지 않습니다. 바꾸면 하루 제한 기록이 초기화됩니다.
- 플레이어는 거래 단말기(블록 또는 휴대용, 제작 가능)나 `/lcterminal` 명령으로 상점을 엽니다. `/lcterminal`은 `config\lightmanscurrency-server.txt`의 `lcterminalCommand=true`로 켜 두었습니다(저장소에는 없는 서버 설정입니다).
- 가격 기준: 구리 코인 1개는 주조기에서 구리 주괴 1개로 만듭니다. 철 코인 = 구리 10개, 금 코인 = 구리 100개. 퀘스트 전체 보상은 한 사람당 약 구리 24만 개어치입니다.
  - 잡화점(cosmos_general): 코인을 쓰는 곳입니다. 진행을 건너뛰게 하는 물건(보스 전리품, 네더라이트, 겉날개, 수선 등)은 팔지 않습니다. 구리 1천 이상 상품(머리, 갑옷 장식 형판, 웨이스톤, 바다의 심장, 불사의 토템, 마법이 부여된 황금 사과 등)은 퀘스트로 모인 큰 코인을 쓰게 하려고 넣었습니다(2026-12-06 첫날 보유량 구리 2천~7만 5천어치).
  - 매입소(cosmos_buyer): 농작물과 몹 전리품을 소량의 코인(철 코인)으로 삽니다. 거래마다 한 사람당 하루 2번까지라 무한 돈벌이가 되지 않습니다.

## 2-2. 사전 생성 단계 확대 (Iris 담당)

플레이어가 비행기로 빨리 멀리 가기 때문에, 아직 생성되지 않은 땅 위를 날면 서버가 버벅입니다. 미리 만들어 두는 범위를 플레이어가 실제로 가는 만큼 넓힙니다.

- 현재(2026-12-06): 오버월드 정사각형 반경 8000(중심 0,0, X와 Z 모두 -8000~8000), 네더 반경 2000. 엔드 반경 4000(2026-12-14 16:10 완료). Otherside 중심 (-2048, -4608) 반경 1500(2026-12-15, 서버가 비면 시작, 0-1 참고).
- 먼저 작업이 끝났는지 봅니다. 멈춘 작업도 `chunky progress`에는 `No tasks running`으로 나오므로, 그것과 함께 `C:\cosmos-server\.chunky-paused-for-players`가 없고 `config\chunky\tasks\minecraft\overworld.properties`가 `cancelled=true`(끝남)일 때만 넓힙니다. 하나라도 아니면 다음 주로 미룹니다.
- 매주 점검 때, 현재 반경 바깥에 플레이어가 실제로 만든 땅이 얼마나 있는지 셉니다. Chunky는 반경 안만 만들기 때문에 바깥의 큰 지역 파일은 플레이어가 다닌 흔적입니다. 1MB 이하 파일은 탐험가 나침반이 남긴 빈 기록이라 셈에서 뺍니다.
  ```powershell
  $R = 8000   # 현재 오버월드 반경
  (Get-ChildItem C:\cosmos-server\world\region -Filter 'r.*.mca' | Where-Object Length -gt 1MB | Where-Object {
      $_.Name -match '^r\.(-?\d+)\.(-?\d+)\.mca$' -and [Math]::Max([Math]::Abs([int]$Matches[1]*512+256), [Math]::Abs([int]$Matches[2]*512+256)) -gt $R
  }).Count
  ```
- 넓히는 기준: 위 숫자가 20 이상이면 오버월드 반경을 1000 늘립니다. 네더는 오버월드 반경의 4분의 1로 맞춥니다(9000이면 2250).
- 공간 확인(넓히기 전에 반드시): 최근 백업 크기 B(`backup-status.json`의 bytes), 새 반경 N, 지금 반경 R이면 예상 백업 크기는 B × (N/R)²입니다.
  minipc의 (C: 남은 공간 + 보관 중인 백업 파일 크기 합)이 예상 백업 크기 × 2.2보다 커야 합니다. mainpc C: 남은 공간도 100GB 이상이어야 합니다. 둘 중 하나라도 모자라면 넓히지 않고 보고합니다.
- 넓히는 방법(접속자 0명일 때, 새벽 권장, 0번의 RCON):
  `chunky world minecraft:overworld` `chunky shape square` `chunky center 0 0` `chunky radius <새 반경>` `chunky start`
  이어서 `chunky world minecraft:the_nether` `chunky center 0 0` `chunky radius <새 네더 반경>` `chunky start`.
  응답에 `confirm`을 요구하면 `chunky confirm`을 보냅니다. 이미 생성된 곳은 건너뜁니다. 진행은 `chunky progress`. 도중에 누가 접속하면 감시 스크립트가 멈추고, 모두 나가면 이어 갑니다(1번 4). 그래서 생성이 며칠에 걸쳐 끝날 수 있고, 다음 주 점검 때 아직 도는 중이면(멈춘 상태 포함) 넓히지 않습니다. 직접 `chunky pause`/`continue`를 보낼 필요는 없습니다.
- 한도: 주인 승인 없이 오버월드 반경 10000을 넘기지 않습니다. 공간 확인이 먼저 막으면 그 전에 멈춥니다.
- 넓힌 뒤 첫 백업(`backup-status.json`)이 success이고 크기가 예상과 비슷한지 확인하고 디스코드에 보고합니다(새 반경, 걸린 시간, 백업 크기).

## 3. 백업

세 가지가 있습니다.

1. SimpleBackups(서버 안, mainpc): `C:\cosmos-server\simplebackups`. 접속자가 있을 때만 3시간마다 만들고, 하루 한 번은 전체, 나머지는 그 전체 이후 바뀐 파일만 담습니다(MODIFIED_SINCE_FULL). 24개, 최대 60GB까지 둡니다. 최근 며칠 안의 시점으로 되돌릴 때 씁니다.
2. 매일 외부 백업(minipc): 작업 스케줄러 `COSMOS Minecraft offsite backup`이 매일 06:10(한국 시각)에 실행됩니다. 사용자 계정 S4U 방식으로 로그인 없이 실행하고, 기존 SSH 키로 mainpc에 접속합니다.
   - 실행 파일: `C:\cosmos-mc\ops\offsite-backup.ps1`, 연결 설정: 같은 폴더의 `offsite-backup.local.json`(Git 제외).
   - mainpc 실행 사본: `C:\cosmos-server\backup-tools\server\snapshot.ps1`, `backup-tools\tools\rcon.py`. 저장소 파일을 고치면 실행 사본도 함께 바꾸고 해시를 비교합니다(minipc의 ops 사본도 마찬가지).
   - 하는 일: Chunky를 잠깐 멈추고, 저장을 끄고, 서버 폴더를 tar 하나로 묶고, 저장을 켜고, Chunky를 잇습니다. 그동안 `.save-off-marker`가 있고, 중간에 죽으면 1번의 감시 스크립트가 저장을 다시 켭니다.
   - 보관: mainpc `C:\cosmos-backup-stage`에 최근 3개, minipc `C:\cosmos-mc`에 최근 2개. minipc는 공간이 모자라면 새 파일을 받기 전에 오래된 것부터 지우되 최신 1개는 남깁니다. 보관 개수는 `offsite-backup.local.json`에 `"keep": 3`처럼 적어 바꿀 수 있습니다.
   - 결과: `C:\cosmos-mc\backup-status.json`의 `success`, `completedAt`, `archive`, `bytes`, `warning`. 실패하면 작업 스케줄러 `LastTaskResult`가 0이 아니고 `error`에 이유가 있습니다.
   - 손으로 한 번 더 백업하려면 minipc 관리자 셸에서 `(Get-ScheduledTask 'COSMOS Minecraft offsite backup').State`가 Running이 아닌지 먼저 보고 `Start-ScheduledTask 'COSMOS Minecraft offsite backup'`를 한 번만 실행합니다. 백업 파일을 손으로 지우지 않습니다.
   - mainpc가 꺼져 있으면 새 백업을 만들 수 없습니다. 그때는 이미 있는 백업을 씁니다.
3. NAS: `\\192.168.0.29\nas\cosmos-mc\`에 2026-12-06의 첫 백업 두 개(05:18, 05:30)가 있습니다. SSH 세션에서는 NAS 인증이 안 되어 자동 복사는 하지 않습니다(`nas=unavailable`은 정상). NAS의 `cosmos-backup` 폴더는 Iris 봇 백업이니 섞지 않습니다.

- tar 내용: 서버 폴더 전체(오래된 백업과 로그 제외, Windows용 jdk 포함)와 `.sha256`.
- 풀기: 먼저 `Get-FileHash` 또는 `sha256sum`으로 .sha256 값과 비교한 뒤 `tar -xf cosmos-server-....tar -C <새 폴더>`(Windows 10 이상과 Ubuntu 모두 tar 내장).
- 폴더째 복사하지 않고 tar 하나로 두는 이유: ipTIME NAS가 SMB로 일부 폴더 목록을 잘못 보여 줘서, 폴더째 복사한 백업에서 파일이 빠졌습니다.

## 3-1. 장애 대응

- 서버가 계속 켜졌다 꺼짐: `console-hidden.log`에 `Starting server...`가 1시간 안에 3번 넘게 나오면 `NO_AUTOSTART`를 만들고 server-stop.ps1, `crash-reports`의 최신 파일과 latest.log 끝부분을 보고합니다. 직전에 바꾼 파일이 있으면 되돌린 뒤 NO_AUTOSTART를 지웁니다.
- 서버가 멈춤: 감시 스크립트가 30분 안에 java를 끕니다. watchdog.log에 기록이 반복되면 보고합니다.
- 월드 손상(청크가 깨짐, 접속하면 튕김): 주인 승인 뒤에만 복원합니다. 순서: 접속자 0명 확인, NO_AUTOSTART, server-stop.ps1, `Rename-Item C:\cosmos-server cosmos-server.bad-<날짜>`, `New-Item -ItemType Directory C:\cosmos-server` 후 바로 `New-Item C:\cosmos-server\NO_AUTOSTART`(NO_AUTOSTART는 이름을 바꾼 옛 폴더로 따라가므로, 새 폴더에 다시 만들지 않으면 푸는 도중 감시 스크립트가 서버를 켭니다), 해시를 확인한 최신 tar를 새 `C:\cosmos-server`에 풀기, SimpleBackups에 더 최근 시점이 있으면 그 zip의 world로 교체(전체 zip을 먼저 풀고, 그 뒤 바뀐 파일 zip을 덮어씀), NO_AUTOSTART 지우기, schtasks /run.
- 디스크: 매주 mainpc C:와 minipc C: 남은 공간을 봅니다. 50GB 아래면 보고합니다.
- 정전: 두 PC가 전기가 돌아오면 스스로 켜지려면 BIOS의 "전원 복구 시 켜짐" 설정이 필요합니다(주인이 해야 하는 일, 아직 확인 안 됨). PC가 켜지지 않으면 집에 있는 사람에게 전원 버튼을 부탁하도록 주인에게 알립니다.

## 4. 집 PC가 죽었을 때 (VPS로 이전)

- 판단 기준: mainpc가 48시간 동안 응답하지 않으면 주인에게 묻고, 72시간 동안 답이 없으면 이전을 시작합니다. 월드는 마지막 백업 시점으로 돌아가므로 디스코드에 그 시각을 알립니다.
- 미리 갖춰져 있어야 하는 것: VPS 개통과 공개 키 등록(2026-12-06 현재 아직 안 됨). 접속 주소는 이미 도메인(mc.dalbitnest.com)으로 바꿔 두었으니, 이전 때는 주인에게 Cloudflare에서 `mc` 기록을 VPS IP의 A 기록(DNS only)으로 바꿔 달라고 부탁하면 됩니다. 휴대폰으로 1분이면 됩니다.
- 이전한 뒤 mainpc가 다시 살아나면 서버가 두 개 뜨지 않게 `C:\cosmos-server\NO_AUTOSTART`를 먼저 만듭니다.

### 4-1. VPS 접속 준비 (주인 도움 한 번 필요)
- SSH 키: minipc의 `~/.ssh/cosmos_contabo`(개인 키), `.pub`(공개 키). 공개 키는 `ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIBCj418YoK0pMBUEGUSxcUJpmMa9fzPpTtQnR8sP5Xzl cosmos-server`.
- 주인이 VPS IP와 root 비밀번호로 한 번 키를 넣어야 합니다. 주인에게 아래 둘 중 하나를 부탁합니다.
  - Contabo 패널에서 이 공개 키를 넣고 OS 재설치(Ubuntu 24.04), 또는
  - 주인이 직접 SSH로 접속하여 minipc의 `.pub` 공개 키를 VPS의 `~/.ssh/authorized_keys`에 등록합니다. root 비밀번호나 개인 키를 AI 채팅에 붙이지 않습니다.
- 이후 접속: `ssh -i ~/.ssh/cosmos_contabo root@<IP>`

### 4-2. 설치
1. `scp -i ~/.ssh/cosmos_contabo server/vps/setup-vps.sh root@<IP>:/root/` 후 `ssh ... 'bash /root/setup-vps.sh'`
2. 서버 올리기: minipc의 최신 tar를 그대로 보냅니다.
   `scp -i ~/.ssh/cosmos_contabo C:/cosmos-mc/cosmos-server-<날짜>.tar root@<IP>:/srv/`
   VPS에서 `tar -xf /srv/cosmos-server-<날짜>.tar -C /srv/cosmos && rm -rf /srv/cosmos/jdk && chown -R mc:mc /srv/cosmos`.
   Windows용 jdk, *.bat, *.ps1, *.cmd는 VPS에서 쓰지 않습니다(남아 있어도 문제는 없습니다).
3. VPS의 `/srv/cosmos/config/packetfixer.properties`에 timeout=180인지 확인합니다.
4. `systemctl start cosmos` → `journalctl -u cosmos -f` 또는 `/srv/cosmos/logs/latest.log`에서 `Done (` 줄 확인.
5. 로컬에서 접속 확인: VPS에서 `RCON_PORT=25598 python3 rcon.py <비번> list`.

### 4-3. 친구 접속 주소 바꾸기
- 기본: 주인에게 Cloudflare에서 `mc.dalbitnest.com` 기록을 VPS IP의 A 기록(프록시 끔, 회색 구름)으로 바꿔 달라고 부탁합니다. 런처와 팩은 바꾸지 않습니다. 몇 분 안에 친구들은 같은 주소로 새 서버에 접속합니다.
- 주인이 답하지 못할 때만: pack/pack.json의 `"server"`를 VPS IP로 바꾸고 packVersion을 올린 뒤 `python tools/pack.py build`, 커밋, 푸시(mainpc가 죽었으면 푸시할 수 없으니 이 방법도 막힙니다). 긴급 이전 때의 이 변경은 런처 배포 금지 규칙의 예외로 허용합니다. 나중에 주인이 DNS를 고치면 다시 `mc.dalbitnest.com`으로 되돌립니다.
- 디스코드에 새 서버로 옮겼다는 안내와, 접속이 안 되면 런처를 다시 켜 달라는 안내를 올립니다.

### 4-4. VPS 운영
- 재시작: `systemctl restart cosmos`(접속자 0명일 때만). 끄기: `systemctl stop cosmos`. 게임 안의 /stop은 다시 켜집니다(Restart=always).
- 서버 안의 SimpleBackups가 자동 백업합니다(`/srv/cosmos/simplebackups`). `config/simplebackups-common.toml`의 maxDiskSize는 2026-12-07 에 디스크가 찰까 봐 15GB 로 줄였다가, 디스크를 435G 로 키운 뒤 2026-12-20 에 60GB 로 되돌렸습니다(2. 반영 기록 참고).
- VPS 백업은 VPS 안에만 있습니다. 한 달에 한 번 최신 전체 백업 zip을 minipc로 받아 둡니다.

## 5. 정기 작업

- 매일(예약 권장): 서버 포트 25565가 열려 있는지, `watchdog.log`에 새 기록이 있는지, `backup-status.json`이 success이고 completedAt이 하루 안쪽인지 봅니다. 이상만 보고합니다.
- 매주: `C:\cosmos-server\console-hidden.log`(서버 콘솔 출력, 재시작 루프가 계속 덧붙임, 하루 약 12MB)가 1GB를 넘으면, 다음 점검 재시작 때 서버가 완전히 꺼진 상태에서 `console-hidden.log.old`로 이름을 바꿉니다(예전 .old는 지움). 켜져 있는 동안에는 파일이 잠겨 있어 바꿀 수 없습니다. 백업 tar에서는 빠져 있습니다.
- 매주: 위 내용과 함께 2-2 사전 생성 점검, 3-1 디스크 점검, latest.log의 `Can't keep up` 빈도, crash-reports를 봅니다. 푸시하지 않은 퀘스트 커밋이 남아 있으면 2번 순서로 서버에 반영한 뒤 푸시합니다.
- 매달 1일: IRIS_PROMPT 5번의 퀘스트 추가(2026-12-06에 분기마다 한 장에서 매달 5~8개로 바꿈). 3, 6, 9, 12월에는 새 장을 시작합니다.
- Iris 예약: 매일 점검과 주간 점검은 Iris가 고정 주기(`every`)로 반복합니다. 이 두 예약은 등록할 때의 지시문을 그대로 저장하므로, minipc의 C:\cosmos-mc\iris\mc-*.md를 고치면 pending 예약 파일의 message도 같이 고칩니다. 매달 퀘스트 예약(mc-monthly-quest.md)은 한 번짜리이고, 다음 회차(다음 달 1일 04:00)까지 30일 이하로 남았을 때 매일 점검이나 주간 점검이 등록합니다. 예약 등록은 Iris 실행 안에서만 됩니다(IRIS_RUN_NONCE). Iris 예약 표식은 60일 뒤 지워져서, 그보다 먼 예약은 실행되지 않고 버려집니다(2026-12-06 Iris 코드로 확인).
