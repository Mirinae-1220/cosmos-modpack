# cosmos 서버 운영과 이전 안내 (Iris용)

주인은 2026-12-06부터 약 20개월 동안 휴대폰으로만 연락할 수 있습니다. 이 문서만 보고 혼자 진행할 수 있게 썼습니다. 확실하지 않으면 멈추고 디스코드로 주인에게 묻습니다. IRIS_PROMPT의 절대 규칙(접속자 0명일 때만 재시작, `ftbquests reload` 금지, 비밀 정보 공개 금지)이 여기에도 그대로 적용됩니다.
이 문서와 server/IRIS_PROMPT.md가 기준입니다. 2026-12-13에 주인은 할 수 있는 일은 판단해서 실행하고 나중에 물으면 답하라고 맡겼습니다(월드가 깨졌을 때의 백업 복원도 미리 승인).

## 0-1. 본 서버는 mainpc입니다 (2026-12-27 주인 결정)

- 옮긴 이유: VPS는 코어 하나하나가 느려서 여럿이 접속하면 서버가 절반 속도로 돌았습니다. 같은 사본으로 재면 mainpc가 청크를 읽고 틱을 도는 일에서 7~15배 빠릅니다(0-3의 성능 비교).
- 이전 기록(2026-12-27): 14:46:24에 접속자 0명인 VPS 서비스를 끄고, 바뀐 파일을 다시 받아 13,637개 파일이 모두 해시까지 같은 것을 확인한 뒤 14:48:03에 mainpc에서 켰습니다(14:48:38 기동, 멈춘 시간 약 2분). VPS에는 `/srv/cosmos/NO_AUTOSTART`를 만들고 서비스 `cosmos`를 disabled로 두었습니다. 15:01에 2번의 끄기와 켜기 순서를 한 번 돌려 확인했습니다(끄기 6초, 켜기 34초).
- 서버 폴더는 `E:\cosmos-server`(NVMe)입니다. `C:\cosmos-server`는 2026-12-07에 멈춘 옛 서버라 쓰지 않습니다. `C:\cosmos-server`, `C:\cosmos-migrate`, `C:\cosmos-backup-stage`, `E:\cosmos-bench`, `E:\cosmos-bench-tools`는 주인에게 묻고 지웁니다.
- 접속 주소는 `stellaris.kro.kr`(집 회선)입니다. 팩 1.1.27부터 pack/pack.json의 `"server"`에 있고, 친구 런처는 플레이를 누를 때마다 이 값을 다시 받으므로 친구가 할 일은 없습니다. `mc.dalbitnest.com`(Cloudflare A 기록)은 VPS를 가리킨 채이고 주인만 바꿀 수 있습니다. 집 인터넷 주소(IP)가 바뀌면 `stellaris.kro.kr`는 저절로 따라가지 않습니다(4-3).
- 설정: server.properties의 view-distance 16과 simulation-distance 10(2027-01-02 주인 요청으로 10과 8에서 올림, VPS는 7과 5), config/sable-server.toml의 sub_level_substeps_per_tick 2(VPS는 1). 배는 플레이어의 시뮬레이션 거리 안에 있어야 보이므로 이제 약 160칸까지 보입니다. 친구 화면에는 각자 게임의 '렌더 거리'(비디오 설정, 처음 값 12)와 서버 값 중 작은 쪽까지 보입니다. 서버는 그 설정과 상관없이 한 사람마다 view-distance만큼 청크를 불러옵니다.
- 보이스챗(UDP 24454): 공유기가 이 포트를 mainpc로 넘기지 않아 바깥 친구는 음성이 되지 않습니다. 2026-12-27에 바깥에서 보낸 패킷을 mainpc에서 잡아 확인했습니다(25565는 TCP와 UDP 모두 들어오고 24454만 들어오지 않음). 주인이 공유기에서 UDP 24454를 mainpc로 넘기면 됩니다. UDP 25565는 Sable이 배 움직임을 보내는 데 쓰므로 보이스챗에 넘기지 않습니다.
- mainpc는 주인이 쓰던 PC입니다. 윈도우 업데이트가 설치되면 11:00~17:00(사용 시간 밖)에 스스로 다시 시작할 수 있습니다(2026-12-09 11:44에 그랬음). 켜지고 1분 뒤 서버가 스스로 켜지고, 저장은 5분마다 하므로 최대 5분이 되돌아갈 수 있습니다. 다만 PC 자체가 켜지지 못할 수 있습니다. 2026-12-09 11:49에 이어진 두 번째 재시작 뒤 2026-12-12 13:44까지 74시간 동안 이벤트 기록이 하나도 없습니다(같은 집의 minipc는 계속 켜져 있어서 정전은 아니고, 윈도우가 뜨기 전에 멈췄거나 전원이 꺼져 있던 것). 2026-11-25에도 비정상 종료가 두 번 있었습니다(07:58, 21:55, 블루스크린 기록 없음). 그래서 mainpc가 응답하지 않으면 바로 4번의 켜기 신호를 보내고, 그래도 켜지지 않으면 집에서 전원 버튼을 눌러 줄 사람이 있는지 주인에게 묻습니다. 윈도우 설정 변경, PC 재시작, 다른 프로그램 종료, 파일 삭제, 설치는 주인에게 묻고 합니다. mainpc에서 봇을 켜지 않습니다.
- 화이트리스트는 끕니다(white-list=false, 2026-12-07과 12-19 주인 결정). 모드팩 저장소와 접속 주소가 공개라 모드를 맞추면 누구나 들어올 수 있으니, 처음 보는 이름이 실제로 접속하면 바로 보고합니다. 모르는 계정 MinecartMadison이 12-05~06, 12-16, 12-19에 시도했지만 모드가 맞지 않아 들어오지 못했습니다. BONKGD08625는 아는 친구입니다(2026-12-19 주인 확인).
- **VPS는 2027-01-05에 끝납니다**(2027-01-02 15:06 주인이 해지, Contabo 접수 메일 확인). 그날 아무 때나 지워질 수 있습니다. 그때까지는 백업을 받아 NAS로 올립니다(3번). 2027-01-05부터는 이렇게 합니다.
  - `ssh cosmos-vps`로 접속하지 않습니다. 같은 IP가 다른 사람에게 넘어갈 수 있습니다. 이 문서와 예약 지시문에서 VPS를 쓰라는 부분(VPS 점검, VPS 공간, NAS 업로드 확인, VPS에서 바깥 접속 확인, 4-1, 4-3의 중계)은 모두 건너뛰고 실패로 보고하지 않습니다.
  - 백업 정상 기준은 `backup-status.json`의 `"success": true`, `"second": "copied"`입니다. `"vps"`는 2027-01-06부터 `"ended"`가 정상입니다.
  - NAS로 가는 길과 집 밖 사본, 대신 켤 서버가 없습니다. NAS 로그인 정보는 VPS에만 있으므로, 주인이 허락하면 VPS가 끝나기 전에 mainpc로 옮겨 NAS 업로드를 잇습니다(2027-01-02에 여쭘, 아직 답 없음).
  - 해지를 되돌리거나 새 서버를 주문하지 않습니다.

## 0-2. 명령 표

mainpc 명령은 minipc에서 `ssh mainpc '명령'`(PowerShell), VPS 명령은 `ssh cosmos-vps '명령'`(bash)으로 보냅니다. 규칙(접속자 0명일 때만, `ftbquests reload` 금지, 비밀 정보 공개 금지)은 어디서나 같습니다.

| 할 일 | mainpc(지금) | VPS(4번으로 켰을 때) |
|---|---|---|
| 콘솔 명령(접속자 확인 등) | `E:\cosmos-server\rcon.cmd list` (여러 개: `rcon.cmd list "chunky progress"`) | `/srv/cosmos-ops/rcon.sh list` |
| 잠수자 내보내기 | `powershell -NoProfile -ExecutionPolicy Bypass -File E:\cosmos-server\kick-afk.ps1` | `/srv/cosmos-ops/kick-afk.sh` (종료 코드 같음: 0 비었음, 1 활동 중, 2 RCON 실패) |
| 서버 끄기(파일 교체용) | 2번의 2, 3 | `touch /srv/cosmos/NO_AUTOSTART && systemctl stop cosmos` 뒤 `systemctl is-active cosmos`가 inactive인지 확인 |
| 다시 켜기 | 2번의 5, 6 | `rm /srv/cosmos/NO_AUTOSTART && systemctl start cosmos` |
| 포트 확인 | `@(Get-NetTCPConnection -LocalPort 25565 -State Listen -ErrorAction SilentlyContinue).Count` | `ss -ltn 'sport = :25565'` |
| 바깥에서 접속 확인 | minipc Git Bash: `ssh cosmos-vps 'python3 -I - stellaris.kro.kr' < server/migrate/mcping.py` | minipc: `python server/migrate/mcping.py mc.dalbitnest.com` |
| 서버 로그 | `E:\cosmos-server\logs\latest.log`, `logs\gc.log` | `/srv/cosmos/logs/latest.log`, `journalctl -u cosmos` |
| 감시 기록 | `E:\cosmos-server\watchdog.log`, `.watchdog-last-run` | `/srv/cosmos/watchdog.log`, `/srv/cosmos/.watchdog-last-run` |
| 스레드 덤프(렉 원인) | `E:\cosmos-server\jdk\bin\jstack.exe (Get-Process java \| Where-Object Path -like "E:\cosmos-server\*").Id` | `kill -3 $(pgrep -u mc java)` 뒤 `journalctl -u cosmos` |
| 매일 백업 | `E:\cosmos-backup-stage\backup-status.json` (3번) | `/srv/backup-stage/cosmos-server-*.tar`, `nas-push-status.json` |
| 남은 공간 | `Get-PSDrive C,E` | `df -h /` |
| 반경 밖 지역 파일 수(2-2) | 2-2의 PowerShell 식 | `/srv/cosmos-ops/count-outside.sh <현재 반경>` |

## 0-3. VPS (대기 서버, 2027-01-05 종료)

- Contabo Cloud VPS Plus 8(Tokyo 2, Ubuntu 24.04, 8코어, 메모리 23GB, 디스크 435GB, 한국 시간). 2026-12-07 04:05부터 2026-12-27 14:46까지 본 서버였습니다. 마크 서버 말고 다른 서비스는 올리지 않습니다.
- 접속: minipc와 mainpc에서 `ssh cosmos-vps`(root, 키 `~/.ssh/cosmos_contabo`). 키로만 들어갈 수 있습니다(`/etc/ssh/sshd_config.d/10-cosmos-keyonly.conf`). 키를 잃으면 Contabo 웹 콘솔(VNC)에서 root 비밀번호로 고칩니다. IP는 디스코드나 문서에 쓰지 않습니다. 여러 줄 명령은 .sh 파일(줄 끝 LF)을 scp로 `/tmp`에 보내 `bash`로 실행하고 지웁니다. SSH, 방화벽, 서비스 설정은 바꾸지 않습니다.
- 서버 폴더 `/srv/cosmos`(계정 mc), systemd 서비스 `cosmos`(종료되면 30초 뒤 다시 켬, Java 21, ZGC, 최대 16GB). 파일을 바꾼 뒤에는 `chown -R mc:mc`를 합니다. 방화벽은 22, 25565(TCP/UDP), 24454(UDP)만 열려 있습니다.
- 운영 스크립트 `/srv/cosmos-ops/`(저장소 server/vps): `watchdog.sh`(10분마다), `snapshot.sh`(06:00), `push-nas.sh`(07:10 전후), `kick-afk.sh`, `rcon.sh`, `count-outside.sh`, `migrate-in.sh`. 서비스가 disabled이면 watchdog.sh와 snapshot.sh는 아무 일도 하지 않습니다. 보안 업데이트 뒤에 서버가 저절로 재시작되지 않게 `/etc/needrestart/conf.d/50-cosmos-no-auto-restart.conf`를 두었습니다.
- 속도: 집에서 VPS로 올리는 것은 여러 줄기를 합쳐 약 75Mbps가 한계이고, VPS에서 집으로는 약 150Mbps입니다.
- 성능 기록(VPS에서 다시 켤 때 참고): 코어가 느려서 view-distance 7, simulation-distance 5, sub_level_substeps_per_tick 1로 낮춰 썼습니다. 2026-12-13에 한 단계 위 상품으로 올렸지만 7%만 빨라졌고, Contabo는 도쿄에 더 빠른 호스트가 없다고 답했습니다(티켓 16240635369). 긴 멈춤의 원인은 구조물 템플릿의 데이터 변환(Steam 'n' Rails, Brewin' and Chewin' 훅 포함)과 새 청크 생성이었습니다. 그래서 config/modernfix-mixins.properties에 mixin.perf.dynamic_structure_manager=false를 넣어 한 번 읽은 템플릿을 버리지 않게 했고(지금도 유지), 범블존, 언더가든, 엔드, Otherside를 미리 만들었습니다(2-2). 자세한 측정은 이 파일의 2026-12-27 이전 커밋에 있습니다.
- 성능 비교(2026-12-20, 주인 요청): 같은 서버 사본(12-20 06:00 tar)을 mainpc `E:\cosmos-bench`(NVMe, 시험용 사본, 127.0.0.1 에만 열림, 게임 25599, RCON 25597, 측정 뒤 꺼 둠)에서 켜고 VPS 와 같은 순서로 측정했습니다(도구 mainpc `E:\cosmos-bench-tools\mc-bench.py`, VPS `/root/mc-bench.py`, 둘 다 접속자가 있으면 멈춤). VPS → mainpc: 켜기 204초 → 33초, 청크 81개를 한 번에 불러오며 멈춘 시간 12.5초 → 1.3초, 집과 큰 배가 있던 자리 주변 162청크를 불러 둔 상태의 평균 틱 23.9ms → 1.6ms(가장 느린 틱 342ms → 4ms. 배는 이미 (-197, -3744) 근처로 옮겨 가 있어서 배 물리 계산은 이 값에 빠져 있습니다. mainpc 에서 그 배와 주변 81청크를 불러 두면 평균 3.2ms 였고, VPS 에서는 재지 않았습니다), 새 청크 1600개 생성 422초 → 60초, 바이옴 찾기(계산만) 55.6초 → 17.5초. 계산만 하는 일은 약 3배, 청크를 읽고 틱을 도는 실제 부하는 7~15배 빠릅니다. 접속자가 없는 상태의 시험이라 실제 플레이 부하(엔티티 추적, 몹 생성, 청크 전송)는 빠져 있습니다. 이 시험으로 VPS 오버월드 (9000, 9000) 반경 320 에 청크 1600개가 새로 생겼습니다. `/forceload remove all` 이 청크 하나를 남겨서(-61, -184) `forceload query` 로 확인하고 따로 풀었습니다.

## 0. 자주 쓰는 명령 (mainpc, PowerShell)

- RCON 명령 보내기(예: 접속자 확인): `E:\cosmos-server\rcon.cmd list`. 여러 명령을 한 번에 보낼 수 있습니다: `rcon.cmd list "chunky progress"`. 응답은 `list -> There are 0 of a max of 20 players online` 형태입니다.
- 길거나 따옴표가 섞인 명령은 .ps1 파일을 `scp 파일.ps1 mainpc:AppData/Local/Temp/`로 보내 `ssh mainpc 'powershell -NoProfile -ExecutionPolicy Bypass -File $env:TEMP\파일.ps1; Remove-Item $env:TEMP\파일.ps1'`로 실행합니다. 한글이 든 .ps1은 UTF-8 BOM으로 저장합니다.
- 서버 켜기와 끄기는 관리자 권한 셸에서만 합니다(아래 1번). Iris가 `ssh mainpc`로 들어간 셸은 관리자 계정이라 관리자 권한입니다. 처음 한 번 `([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole('Administrators')`가 True인지 확인합니다.

## 1. 지금 상태 (2026-12-27)

- 서버: 집 PC(mainpc)의 `E:\cosmos-server`에서 돌아갑니다(0-1). Windows, 포트 25565, RCON 127.0.0.1:25598(비밀번호는 server.properties의 rcon.password).
- 자동 시작과 감시: 예약 작업 `cosmos-server`(SYSTEM 계정)가 부팅 1분 뒤와 10분마다 `server-watchdog.ps1`을 실행합니다. 로그인하지 않아도 됩니다. 이 스크립트가 하는 일:
  1. 서버가 꺼져 있으면 켭니다.
  2. 백업이 저장을 꺼 둔 채 중간에 죽었으면(`.save-off-marker`가 20분 넘게 남음) 저장을 다시 켜고, 멈춰 둔 Chunky를 이어 줍니다.
  3. 포트는 열려 있는데 RCON이 3번 연속(약 30분) 답하지 않으면 서버가 멈춘 것으로 보고 java를 끕니다. 재시작 루프가 10초 뒤 다시 켭니다. 이 서버는 `max-tick-time=-1`이라 마인크래프트 자체 감시가 꺼져 있어서 이 장치가 대신합니다.
  4. 사전 생성(Chunky)은 아무도 없을 때만 돌게 합니다. 접속자가 있으면 `chunky pause`, 모두 나가면 `chunky continue`를 보냅니다(멈춘 표시 파일 `.chunky-paused-for-players`). 백업 중이거나 백업 표시 파일이 남아 있으면 백업 쪽이 Chunky를 다루므로 건드리지 않습니다. 사람이 들어온 뒤 최대 10분은 계속 돌 수 있습니다.
  - 한 일은 모두 `E:\cosmos-server\watchdog.log`에 남습니다. 꺼진 서버를 켠 일은 `server was not running; starting it`으로 남습니다(재시작 루프가 다시 켜는 중일 때는 남기지 않습니다). 파일 첫 줄은 `watchdog log created`이고, 그 뒤 줄이 없으면 아직 아무 일도 없었다는 뜻입니다. 점검 때 이 파일을 봅니다. 스크립트 오류도 `watchdog error at line ...`으로 남습니다.
  - 감시 작업은 실행할 때마다 `E:\cosmos-server\.watchdog-last-run`에 시각을 적습니다(관리자 권한 없이는 예약 작업 결과를 볼 수 없어서 넣음). 이 시각이 30분보다 오래됐으면 감시 작업이 돌지 않는 것이니 보고합니다.
  - 서버를 일부러 꺼 둘 때(점검)는 먼저 `E:\cosmos-server\NO_AUTOSTART` 파일을 만들고, 끝나면 지웁니다. 이 파일이 있으면 위 네 가지를 모두 하지 않습니다.
  - 서버 프로세스가 SYSTEM으로 돌기 때문에 `server-start.ps1`, `server-stop.ps1`, `schtasks /run /tn cosmos-server`는 관리자 권한 셸에서만 됩니다. 관리자 권한이 아니면 두 스크립트는 안내만 하고 멈춥니다.
  - `server-stop.ps1`은 재시작 루프를 끝내고 `stop`을 보낸 뒤, 서버 java가 완전히 끝날 때까지 최대 5분 기다립니다(포트는 저장이 끝나기 몇 초 전에 닫히므로 포트만 보지 않습니다). "서버가 꺼졌습니다."가 나온 뒤에만 파일을 바꿉니다.
  - 우선순위(2026-12-28 고침): 예약 작업이 켠 프로그램은 CPU, 디스크, 메모리 우선순위가 모두 낮고, 그 안에서 `Start-Process`로 켠 서버도 이를 물려받습니다. 그러면 PC가 바쁠 때 서버가 멈춥니다(CPU를 다 쓰는 프로그램 16개를 돌리면 12초 동안 응답 없음, 같은 드라이브를 다른 프로그램이 계속 읽으면 읽기 한 번에 526ms). 그래서 `server-start.ps1`은 WMI(`Win32_Process`의 `Create`)로 서버를 켭니다. 보통 우선순위에서는 같은 시험에서 20 TPS와 16ms였습니다. 확인: mainpc에서 `(Get-CimInstance Win32_Process -Filter "Name='java.exe'").Priority`가 8이면 보통, 6이면 낮은 것입니다. 백업 작업 `cosmos-backup`은 서버에 양보하도록 낮은 우선순위로 둡니다.
  - 방화벽: `cosmos-server java TCP/UDP` 규칙이 E:\cosmos-server\jdk\bin\java.exe를 허용합니다. 게임 포트(TCP 25565, UDP 25565와 24454)만 엽니다(2026-12-27 E:로 다시 적용, minipc에서 25565 열림과 RCON 25598 막힘 확인). RCON은 mainpc 안에서만 씁니다(`ssh mainpc` 뒤 127.0.0.1).
  - Java 설정: `E:\cosmos-server\user_jvm_args.txt`(저장소에 없음). 2026-12-06부터 최대 메모리 16GB, ZGC(서버를 멈추지 않고 메모리 정리), 메모리 정리 기록 `logs\gc.log`입니다. 이전 설정(10GB, 기본 방식)은 `user_jvm_args.txt.bak-20261206`. 이 PC에서 서버 말고 다른 곳이 약 30GB를 쓰므로 20GB를 넘기지 않습니다. latest.log에 `Can't keep up`이 잦으면 같은 시각의 gc.log에 `Allocation Stall (`로 시작하는 줄이나 수십 ms 넘는 `Pause`가 있는지 보고 보고합니다(`Allocation Stalls: 0 0 0 0` 같은 통계 줄은 정상입니다). 2026-12-06 재시작 직후 실제 사용량은 1.7~2.4GB였습니다.
- 친구 접속 주소: `stellaris.kro.kr`(팩 1.1.27부터 pack/pack.json의 `"server"`, 0-1). 런처가 플레이를 누를 때마다 manifest.json에서 읽으므로, 주소를 바꿀 때 런처를 다시 배포하지 않습니다.
- 도메인: dalbitnest.com(Cloudflare, 주인 계정), stellaris.kro.kr(내도메인.한국, 주인 계정). Iris에게는 둘 다 바꿀 권한이 없습니다.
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
- 2026-12-12(서버 전용, 팩 1.1.22): 렉 보정 모드 cosmos-perf 1.0.0(소스 `server-mods/cosmos-perf`, jar `pack/files/server/mods/cosmos-perf-1.0.0.jar`). 손에 든 지도(`MapItem.update`)와 Tide 2.1.1 의 주변 블록 검사(`FishingInfoManager.scanForNearbyInformationalBlocks`)가 아직 다 불러오지 않은 청크를 서버 스레드에서 불러오며 기다리던 것을, 이미 불러온 청크만 읽게 바꿨습니다(`getChunkNow`, 안 불러온 곳은 지도는 건너뛰고 Tide 는 공기로 봄). 12-07~12-09 멈춤 표본 146개 중 29개가 이 두 곳이었습니다. mainpc 의 시험 서버(새 월드)에서 두 곳에 보정이 들어간 것을 바이트코드로 확인했습니다. 빌드는 `build.sh <서버 폴더> <JDK 21 bin>`(mainpc 의 E:\cosmos-server\jdk 사용, VPS 에는 javac 가 없음). Tide 를 바꾸면 대상 메서드가 그대로인지 확인합니다(바뀌면 그 클래스가 처음 쓰일 때 Mixin 오류가 납니다). 실서버에는 접속자 0명일 때 /root/cosmos-perf-deploy.sh(유닛 cosmos-perf-deploy, 2026-12-14 12:00 까지 대기, 로그 /root/cosmos-perf-deploy.log)가 넣고, 켜지지 않으면 jar 를 빼고 되돌립니다. 문제가 생기면 mods 에서 cosmos-perf-1.0.0.jar 를 빼고 재시작합니다.
- 2026-12-13(서버 설정만): Contabo 업그레이드 뒤에도 CPU 가 거의 그대로여서 주인 허락으로 server.properties 의 simulation-distance 5→4(view-distance 7 그대로), 디스크 435G. 자세한 내용은 0-3 의 성능 기록.
- 2026-12-20(서버 전용, 팩 1.1.23): 친구(Topsynsee) 요청으로 Sable 수정 모드 `Create-Aeronautics:Compatibility + Bug fixes`(Modrinth cacb, 파일 fuck-sable-1.8.0.jar, Sable 2.0.6 대응) 추가. Sable 이 자체로 선언한 비호환(Sodium 0.8.12 미만, ScalableLux, Sable Companion 1.6 초과)은 우리 팩에 해당 없고, Leaves Be Gone 충돌은 우리가 쓰는 21.1.1 에서 고쳐져 있음. 이 모드는 서버를 죽이거나 멈추게 하는 Sable 문제를 막는 수정 모음이고(Rust 패닉, 저장 파일 손상, 이상한 엔티티 검색과 긴 레이캐스트로 인한 멈춤, 전용 서버에서의 Aeronautics 증기 배출구와 Simulated 타자기 충돌, Carry On 으로 배 위에 놓을 때 공허로 떨어짐 등), 설정은 서버 `config/fucksable/config.json`(저장소 pack/files/server 에도 있음). 한 구조물의 블록 수를 8192 로 막는 `sublevel-volume-limit` 은 이미 있는 큰 구조물(약 96x129x32)을 해치지 않게 끄고, 저장 방식을 바꾸는 `async-save`, 실험 기능 `world-height-override`, 장난 기능 `fuck-op-player`, 버그 활용 수정 `aeronautics-slime-bearfix`, ScalableLux 관련 둘은 끔. 자동 업데이트는 꺼져 있고 시작 때 GitHub 에서 새 버전 여부만 봄. `/fucksable` 명령으로 항목별 켜고 끔. 문제가 생기면 mods 에서 fuck-sable-1.8.0.jar 를 빼고 재시작합니다. 같은 날 `sable storage find_all_sub_levels` 로 본 물리 구조물은 오버월드 4개뿐이고 가장 큰 것은 중심 약 (-913, 186, -2957), 크기 약 96x129x32 입니다.
- 2026-12-20(팩 1.1.24, 클라이언트와 서버 모두): 친구 요청으로 `Waystones: Sable (Create Aeronautics Addon)` 2.0.0-SNAPSHOT(Modrinth waystones-sable, 파일 waystonessable-2.0.0-SNAPSHOT.jar) 추가. 배(Sable 서브레벨) 위의 전송석으로 순간이동, 거리 계산, 조립과 해체 때 전송석 유지가 되게 합니다. 안정판 1.0.7 은 Waystones 21.1.39 와 Sable 2.0.3 기준으로 만들어졌고, 2.0.0-SNAPSHOT(베타)은 우리가 쓰는 Waystones 21.1.46 이상과 Sable 2.0.6 이상을 요구해서 이것을 고정 버전으로 넣었습니다(pack.py 는 안정판만 고르므로 mods.json 에 versionId 를 직접 고정). 배 위 전송석이 "목적지가 세계 밖" 이라고 나오는 문제(GitHub WaystonesSable #13)는 이 베타에서 고쳐졌는지 확인되지 않았습니다. 문제가 생기면 팩과 서버 mods 에서 빼고 재시작합니다.
- 2026-12-20(서버 설정만, 주인 허락): SimpleBackups 의 maxDiskSize 를 15GB 에서 60GB 로 올리고 접속자 0명일 때 재시작했습니다(이전 설정 사본 /root/simplebackups-common.toml.bak-20261220). 15GB 에는 전체 백업(약 14.3GB)이 하나만 들어가서 새 전체 백업이 생기면 이전 전체 백업이 바로 지워졌고, 그 사이의 3시간 간격 백업은 바탕이 없어져 복구에 쓸 수 없었습니다. 이제 전체 백업이 3개쯤 남습니다(디스크 435G 중 87G 사용). 저장소 pack/files/server/config 의 사본도 서버와 같게 맞췄습니다(12-06 에 바꾼 MODIFIED_SINCE_FULL, 하루 한 번 전체, 24개가 저장소에는 빠져 있었음). 같은 날 오래된 백업이 지워지는 것도 확인했습니다. VPS 는 최신 2개, NAS 는 12-12~12-20 에 올린 9개 중 규칙대로 12-13·12-18·12-19·12-20 만 남았고, SimpleBackups 는 지울 때 로그에 `Successfully deleted` 를 남깁니다. NAS 업로드 스크립트는 지운 파일을 기록하지 않습니다(주인 판단으로 그대로 둠).
- 2026-12-20(팩 1.1.25, 클라이언트 전용): 친구(Topsynsee) 요청으로 `Contraption Lights` 1.6.2(Modrinth contraption-lights) 추가. Create 장치와 Sable 부분 레벨(배)에 단 빛이 이미 있는 LambDynamicLights 로 함께 움직입니다. 서버에는 넣지 않았습니다. 네트워크 메시지가 선택 사항이고 등록하는 것은 Veil 클라이언트 레지스트리뿐이라 서버에 없어도 접속됩니다. 서버에 넣어 실제 빛 블록을 놓는 모드는 VPS 부하 때문에 쓰지 않습니다. pack.json forceSide 에 client 로 고정했고, 색 있는 빛(enableColoredLight)은 기본으로 꺼져 있습니다. 문제가 생기면 `python tools/pack.py remove contraption-lights` 후 푸시합니다.
- 2026-12-21(팩 1.1.26): 친구(Topsynsee) 요청으로 Create: Connected 1.3.4, Create Crafts & Additions 1.7.2, Create Aeronautics and Connected Fluid Vessel Compatability 1.0.0, Create Additions - Sable Compat 0.1.13(베타라 mods.json 에 versionId 고정, 필요한 sablecompanion 1.6.0 은 Sable 안에 들어 있음) 추가. 판단으로 Create: Crafts & Additions and Aeronautics Compat 1.0.0(서버 전용, 도킹 커넥터 전력 전달), Create Aeronautics: Compatibility 1.1.3(Etched, Storage Drawers, 조립 보조), Jade Sable Compat 1.3.0(클라이언트 전용)도 추가. 넣기 전에 모든 mixin 대상이 우리 버전에 있는지 확인했고, mainpc 시험 사본(`E:\cosmos-bench`)에서 켜서 큰 배를 불러 봤습니다. 실서버 시작 오류는 Create: Connected 의 Dye Depot 전리품 표 16개만 늘었습니다(그 모드가 없어서 나는 무해한 오류). 뺀 것: Ars Sable(Modrinth 의존성이 없는 프로젝트를 가리켜 pack.py 가 받지 못하고 아직 개발 중), Carry On + Aeronautics Compat(Sable 2.0 이전판이고 cacb 의 carryon-compat 과 겹침), Sable Assembly Fix(내려받기가 적고 Create Aeronautics: Compatibility 와 같은 곳을 고침). 문제가 생기면 해당 jar 를 서버 mods 에서 빼고 `python tools/pack.py remove <id>` 후 푸시합니다. 그 모드의 블록은 모드를 빼면 사라집니다.
- 2026-12-21 01:42(서버 설정만): 친구(Topsynsee)가 배에서 조금만 멀어져도 배가 안 보인다고 알려 와서 simulation-distance 를 4→5 로 올리고 재시작했습니다(백업 /root/server.properties.bak-20261221-sim4). Sable 은 플레이어의 시뮬레이션 거리(블록 틱 범위) 안에 있는 배만 서버에 불러옵니다(SubLevelHoldingChunk.canLoadSubLevel → PhysicsChunkTicketManager.isChunkLoadedEnough = DistanceManager.inBlockTickingRange, javap 로 확인). sable-common.toml 의 sub_level_tracking_range(320)는 이미 불러온 배를 보내는 거리라 상관없습니다. 그래서 4 에서는 배 한가운데에서 약 70칸, 5 면 약 80칸, 6 이면 약 100칸까지 보입니다. 계산 범위는 5 가 4 의 약 1.5배, 6 이 약 2배입니다. 친구가 5 를 골랐고, 부족하면 6, 렉이 심하면 4 로 되돌립니다. 멀리서도 배를 보이게 하는 Separate Sable Render Distance 는 Distant Horizons 같은 원거리 지형 모드가 꼭 있어야 하고 Sable 추적을 다시 써서 넣지 않았습니다.
- 2026-12-27(팩 1.1.27): 주인 결정으로 본 서버를 VPS에서 mainpc `E:\cosmos-server`로 옮기고 접속 주소를 `stellaris.kro.kr`로 바꿨습니다. VPS 때문에 낮췄던 view-distance, simulation-distance, Sable substeps를 되돌렸습니다(0-1). 매일 백업은 mainpc가 만들어 VPS를 거쳐 NAS로 올립니다(3번).
- 2027-01-01(팩 1.1.28): 1월 퀘스트 8개를 '관문 도전' 장(개척지와 정점 재도전)과 '서버 공동 프로젝트' 장(하늘 항구 3단계, 비행선 부품, 하늘 순찰, 마법 재료 창고)에 추가해 440개가 됐습니다. 같은 날 1.1.29 에서 '하늘 순찰'을 팬텀 막 납품에서 나가 2마리 처치로 바꾸고, 종류별 처치 목표가 `#minecraft:zombies` 처럼 보이던 것에 한국어 이름을 붙였습니다. 같은 재시작 때 SimpleBackups 의 saveAll 을 true 에서 false 로 바꿨습니다. 백업 직전에 강제 저장을 시키면 `world\data` 파일을 쓰는 동안 백업이 그 파일을 읽어서, Windows 에서는 그 저장이 실패할 수 있습니다(로그에 `Could not save data`, 2026-12-29 06:34 에 minecolonies_colony_manager.dat 에서 1번, 다음 저장 때 정상). SimpleBackups 4.0.30 까지 고쳐지지 않은 문제입니다. 이제 게임 안 백업에는 마지막 자동 저장(5분 간격) 때의 상태가 담깁니다. 매일 05:00 전체 백업은 따로 저장을 끝낸 뒤 묶으므로 그대로입니다.
- 주의(2026-12-28 조사): Sable 2.0.6 은 Sodium 0.8.12-alpha.2~0.8.13 에서만 켜집니다(Sodium 0.8.14 이상은 Sable 안의 Veil 4.3.2 와 맞지 않아 클라이언트가 시작되지 않음, sable #1709). 2026-12-20 에 나온 Sable 2.0.7(배 저장 파일이 드물게 깨지는 문제 수정, Veil 4.6.0)은 반대로 Sodium 0.8.14-beta.3 이상만 받습니다. 그래서 Sable 2.0.7 과 Sodium 0.8.15 는 서버와 모든 클라이언트에서 한 번에 올려야 합니다. 아직 올리지 않았고, 주인이나 친구가 원할 때 올립니다. 확인한 것: 모드 239개의 클래스와 mixin 연결을 새 버전과 대조해 끊기는 곳 없음, mainpc 시험 사본(`E:\cosmos-bench`)에서 2.0.7 로 켜서 2.0.6 이 저장한 큰 배(블록 21,608개)를 불러옴. 확인하지 못한 것: 클라이언트 화면. Iris 1.8.14-beta.1 이 Sodium 의 `push` 에 거는 선택 연결이 0.8.14 부터 이름이 바뀌어(`sodium$push`) 빠지므로, 올린 뒤 셰이더를 켠 화면을 친구에게 봐 달라고 합니다. Iris 는 1.8.14-beta.1 이 최신입니다. 그 밖에 알려진 Aeronautics 문제: 배 위 침대를 부활 지점으로 쓴 사람이 죽으면 서버가 반복해서 꺼질 수 있음(sable #1733, 2.0.6 에서 신고, 우리 월드에는 `world\region` 에 r.40001 같은 파일이 없어 해당 없음), Open Parties and Claims 는 Aeronautics 를 지원하지 않음(자기 땅에서 조립기 사용 불가, 배 드릴이 남의 땅을 부숨), Entity Culling 때문에 움직이는 배 위의 플레이어가 안 보일 수 있음, Carry On 으로 플레이어를 들고 배에 오르면 서버가 멈출 수 있음(pickupPlayers=false 권장, 아직 바꾸지 않음), Sophisticated Storage 와 MineColonies 선반, Farmer's Delight 냄비는 조립할 때 아이템이 복사될 수 있음.
- 2027-01-01(팩 1.1.30): 주인 허락을 받아 튕김이나 아이템 문제를 고친 모드 6개를 서버와 클라이언트에 함께 올렸습니다(09:30 재시작, 접속자 0명). Carry On 2.2.6→2.2.8(물건을 든 채 Create 창고 관리인 창을 열면 튕김), [Let's Do] Foundation 1.1.0→1.1.5(기계가 음식 블록을 놓으면 튕김, 인벤토리가 가득 차면 옷장이 갑옷을 지움, 재시작하면 배운 조리법이 사라짐), Sophisticated Core 1.5.44→1.5.55와 Backpacks 3.26.23→3.26.28과 Storage 1.6.24→1.6.32(아이템 복사), Friends&Foes 5.0.6→5.0.9(좀비 말 함정에서 서버가 튕김). 시험 서버에서 본 서버 배낭 파일로 확인: 가장 많이 든 배낭 6개에서 꺼낸 아이템과 줄어든 아이템이 정확히 같고, 내용이 있는 나머지 배낭도 그대로입니다. 저장할 때 빈 기록(`{}`) 3개만 목록에서 빠졌습니다. Foundation 1.1.5에는 땅 보호 기능이 새로 들어 있고 기본으로 꺼져 있습니다(`config\foundation-common.toml`의 `enableClaims = false`). 땅 보호는 Open Parties and Claims가 맡으므로 켜지 않습니다. `sophisticatedcore-common.toml`의 `enabledItems`는 새 판에서 `disabledItems`로 바뀌었고, 꺼 둔 아이템이 없어서 달라지는 것은 없습니다. 문제가 생기면: 서버의 `mods-removed`에 있는 옛 jar 6개를 `mods`로 되돌리고 새 jar 6개를 빼고, 팩도 `pack/mods.json`의 이 6개를 이전 커밋 값으로 되돌려 다시 만듭니다.
- 2027-01-02(팩 1.1.32): 주인 요청으로 view-distance 10→16, simulation-distance 8→10으로 올리고 사전 생성을 넓혔습니다(2-2). 시험 사본(05:00 백업의 월드)에서 친구 집 세 곳에 동시에 사람이 있는 만큼 청크를 불러 두고 재면 평균 틱이 시뮬레이션 거리 8에서 8.4ms, 10에서 11.2ms, 12에서 16.4ms였습니다(한계 50ms, 접속자가 없는 시험이라 실제 부하는 더 큼). 이미 만든 청크는 초당 약 700개를 불러오고, 청크 하나가 메모리를 약 0.4MB 쓰므로 시야거리 16은 한 사람에 약 0.5GB입니다. 렉이 생기면 먼저 simulation-distance를 8로 되돌립니다(이전 설정 사본 `server.properties.bak-20270102`). 월드가 커지면 게임 안 백업도 커지므로 SimpleBackups의 maxDiskSize를 60GB에서 100GB로 올렸습니다.
- 2027-01-02(서버 전용, cosmos-perf 1.0.1): 에테르 1.5.10은 지형을 만드는 스레드에서 던전 위치를 찾다가, 자기만 만들 수 있는 청크를 기다리며 영원히 멈출 수 있습니다(The-Aether #2873). 그러면 서버를 다시 켤 때까지 에테르에서 새 땅이 만들어지지 않습니다. 시험 사본에서 사전 생성이 3,509청크에서 멈추는 것을 스레드 덤프로 확인했고, 아직 배포되지 않은 수정(#2913)과 같은 방법으로 고친 뒤 35,721청크를 끝까지 만들었습니다. 에테르가 이 수정을 담아 새로 나오면 `AetherDungeonFilterMixin`과 neoforge.mods.toml의 aether 의존성을 뺍니다. 에테르를 1.5.10이 아닌 버전으로 바꾸면 이 의존성 때문에 서버가 켜지지 않으니 함께 고칩니다. 옛 jar는 `mods-removed`에 있습니다.
- 퀘스트 글 파일만 바꿀 때 주의: 서버가 꺼지면서 퀘스트 파일을 다시 저장할 수 있으니, 파일 교체는 서버가 완전히 꺼진 뒤에 합니다(아래 순서의 3번 뒤).
- 앞으로 서버 파일을 바꿀 때 순서:
  1. 0번 명령으로 `list`를 보내 접속자 0명 확인. 접속자가 있으면 `powershell -NoProfile -ExecutionPolicy Bypass -File E:\cosmos-server\kick-afk.ps1`을 실행합니다. 모두 15분 넘게 움직이지 않았으면(위치와 시선이 그대로) 1분 경고 뒤 내보내고 종료 코드 0을 내니 바로 2번으로 갑니다. 1이면 누군가 활동 중이니 미룹니다(최대 약 17분 걸림). 내보낸 사람이 곧바로 다시 들어올 수 있으니 3번 직전에 `list`를 한 번 더 봅니다. `E:\cosmos-server\.save-off-marker`가 있으면 05:00 백업이 월드를 묶는 중이니 없어질 때까지(1분 안쪽) 기다립니다.
  2. `New-Item E:\cosmos-server\NO_AUTOSTART`
  3. 관리자 셸에서 `powershell -NoProfile -ExecutionPolicy Bypass -File E:\cosmos-server\server-stop.ps1`, "서버가 꺼졌습니다." 확인. 5분이 지나도 안 꺼지면 멈추고 보고합니다.
  4. 파일 교체: minipc Git Bash에서 저장소의 폴더나 파일을 같은 경로로 보냅니다. 예(퀘스트): `scp -r /c/cosmos-mc/cosmos-modpack/pack/files/both/config/ftbquests/quests mainpc:E:/cosmos-server/config/ftbquests/`. 서버 전용 파일(pack/files/server)도 같은 방법으로 `E:/cosmos-server/` 아래 같은 경로에 둡니다. 서버에만 있는 파일은 지우지 않습니다.
  5. `Remove-Item E:\cosmos-server\NO_AUTOSTART`
  6. `schtasks /run /tn cosmos-server`(관리자 셸) 또는 10분 기다림
  7. `E:\cosmos-server\logs\latest.log`에서 확인합니다.
     - `Loaded 9 chapter groups, 27 chapters, 408 quests` 같은 줄(숫자는 그때그때 다름)
     - `puffish_skills`가 들어 있고 `loaded successfully`로 끝나는 줄. 데이터팩 파일 하나만 틀려도 스킬트리 전체가 안 뜹니다.
- 서버에서 정상 동작을 확인한 뒤에만 main에 푸시합니다. 서버보다 먼저 main에 올리면 친구들 접속이 어긋날 수 있습니다.

## 2-1. 서버 상점 (Lightman's Currency 영구 상점)

- 상품과 가격 변경은 주인 승인 뒤에만 합니다. Iris는 이상한 점(너무 싸서 돈이 쏟아지는 거래 등)을 보고만 합니다.
- 원본: 저장소 `tools/gen_shop.py`. 상품, 개수, 가격(구리 코인 단위), 하루 제한을 이 파일에서 고칩니다. 결과 파일을 손으로 고치지 않습니다.
- 만들기: `python tools/gen_shop.py <임시 파일>`로 만든 파일을 서버의 `E:\cosmos-server\config\lightmanscurrency\PersistentTraders.json`에 덮어씁니다.
- 반영: 2번 순서대로 서버를 재시작합니다(`lcconfig reload`도 있지만 동작을 확인하지 않았으니 재시작을 씁니다). 로그에 `Successfully loaded persistent trader 'cosmos_general'`, `'cosmos_buyer'`가 나와야 하고 `Error parsing item trade`가 없어야 합니다.
- 상점 ID(cosmos_general, cosmos_buyer)는 바꾸지 않습니다. 바꾸면 하루 제한 기록이 초기화됩니다.
- 플레이어는 거래 단말기(블록 또는 휴대용, 제작 가능)나 `/lcterminal` 명령으로 상점을 엽니다. `/lcterminal`은 `config\lightmanscurrency-server.txt`의 `lcterminalCommand=true`로 켜 두었습니다(저장소에는 없는 서버 설정입니다).
- 가격 기준: 구리 코인 1개는 주조기에서 구리 주괴 1개로 만듭니다. 철 코인 = 구리 10개, 금 코인 = 구리 100개. 퀘스트 전체 보상은 한 사람당 약 구리 24만 개어치입니다.
  - 잡화점(cosmos_general): 코인을 쓰는 곳입니다. 진행을 건너뛰게 하는 물건(보스 전리품, 네더라이트, 겉날개, 수선 등)은 팔지 않습니다. 구리 1천 이상 상품(머리, 갑옷 장식 형판, 웨이스톤, 바다의 심장, 불사의 토템, 마법이 부여된 황금 사과 등)은 퀘스트로 모인 큰 코인을 쓰게 하려고 넣었습니다(2026-12-06 첫날 보유량 구리 2천~7만 5천어치).
  - 매입소(cosmos_buyer): 농작물과 몹 전리품을 소량의 코인(철 코인)으로 삽니다. 거래마다 한 사람당 하루 2번까지라 무한 돈벌이가 되지 않습니다.

## 2-2. 사전 생성 단계 확대 (Iris 담당)

플레이어가 비행기로 빨리 멀리 가기 때문에, 아직 생성되지 않은 땅 위를 날면 서버가 버벅입니다. 미리 만들어 두는 범위를 플레이어가 실제로 가는 만큼 넓힙니다.

- 현재(2027-01-02에 넓힘): 오버월드 정사각형 반경 10000(중심 0,0, X와 Z 모두 -10000~10000), 네더 반경 4000, 황혼의 숲 반경 3000, 에테르 반경 3000, 엔드 반경 4000(모두 중심 0,0), 범블존과 언더가든 중심 (-512, -1280) 반경 1500, Otherside 중심 (-2048, -4608) 반경 1500. 네더와 황혼의 숲은 친구들이 최근에 다닌 거리(네더 2800, 황혼의 숲 1900)를 보고 정했습니다. 2027-01-02 15:45에 시작했고, 끝났는지는 아래 방법으로 봅니다.
- 먼저 작업이 끝났는지 봅니다. 멈춘 작업도 `chunky progress`에는 `No tasks running`으로 나오므로, 그것과 함께 `E:\cosmos-server\.chunky-paused-for-players`가 없고 `config\chunky\tasks\minecraft\overworld.properties`가 `cancelled=true`(끝남)일 때만 넓힙니다. 하나라도 아니면 다음 주로 미룹니다.
- 매주 점검 때, 현재 반경 바깥에 플레이어가 실제로 만든 땅이 얼마나 있는지 셉니다. Chunky는 반경 안만 만들기 때문에 바깥의 큰 지역 파일은 플레이어가 다닌 흔적입니다. 1MB 이하 파일은 탐험가 나침반이 남긴 빈 기록이라 셈에서 뺍니다.
  ```powershell
  $R = 10000   # 현재 오버월드 반경
  (Get-ChildItem E:\cosmos-server\world\region -Filter 'r.*.mca' | Where-Object Length -gt 1MB | Where-Object {
      $_.Name -match '^r\.(-?\d+)\.(-?\d+)\.mca$' -and [Math]::Max([Math]::Abs([int]$Matches[1]*512+256), [Math]::Abs([int]$Matches[2]*512+256)) -gt $R
  }).Count
  ```
- 넓히는 기준: 오버월드는 한도(반경 10000)에 닿았으므로, 위 숫자가 20 이상이면 넓히지 않고 주인에게 묻습니다.
- 공간 확인(넓히기 전에 반드시): 최근 백업 크기 B(`E:\cosmos-backup-stage\backup-status.json`의 bytes), 새 반경 N, 지금 반경 R이면 예상 백업 크기는 B × (N/R)²입니다.
  mainpc E: 남은 공간이 예상 백업 크기 × 5, VPS `df /`의 남은 공간이 예상 백업 크기 × 4보다 커야 하고, 예상 백업 크기가 40GB를 넘지 않아야 합니다(그보다 크면 05:00에 시작한 전송이 07:10 NAS 업로드 전에 끝나지 않음). 하나라도 맞지 않으면 넓히지 않고 보고합니다.
- 넓히는 방법(접속자 0명일 때, 새벽 권장, 0번의 RCON):
  `chunky world minecraft:overworld` `chunky shape square` `chunky center 0 0` `chunky radius <새 반경>` `chunky start`
  이어서 `chunky world minecraft:the_nether` `chunky center 0 0` `chunky radius <새 네더 반경>` `chunky start`.
  응답에 `confirm`을 요구하면 `chunky confirm`을 보냅니다. 이미 생성된 곳은 건너뜁니다. 진행은 `chunky progress`. 도중에 누가 접속하면 감시 스크립트가 멈추고, 모두 나가면 이어 갑니다(1번 4). 그래서 생성이 며칠에 걸쳐 끝날 수 있고, 다음 주 점검 때 아직 도는 중이면(멈춘 상태 포함) 넓히지 않습니다. 직접 `chunky pause`/`continue`를 보낼 필요는 없습니다.
- 생성을 시작하면 `E:\cosmos-bench-tools\chunky-guard.py`(저장소 server/chunky-guard.py)도 pythonw로 함께 켭니다. 감시 스크립트는 10분마다 보지만, 이것은 서버 로그를 보고 있다가 누가 접속하면 몇 초 안에 Chunky를 멈춥니다. 이어 가는 것은 감시 스크립트가 합니다. 모두 끝나면 스스로 꺼지고, 진행은 같은 폴더의 chunky-guard.log에 10분마다 남습니다. PC가 다시 시작되면 꺼진 채로 있습니다.
- 한도: 주인 승인 없이 오버월드 반경 10000을 넘기지 않습니다. 공간 확인이 먼저 막으면 그 전에 멈춥니다.
- 넓힌 뒤 첫 백업(`backup-status.json`)이 success이고 크기가 예상과 비슷한지 확인하고 디스코드에 보고합니다(새 반경, 걸린 시간, 백업 크기).

## 3. 백업

세 겹입니다.

1. SimpleBackups(서버 안): `E:\cosmos-server\simplebackups`. 접속자가 있을 때만 3시간마다 만들고, 하루 한 번은 전체, 나머지는 그 전체 이후 바뀐 파일만 담습니다(MODIFIED_SINCE_FULL). 24개, 최대 100GB까지 둡니다. 백업 직전에 강제 저장은 하지 않습니다(saveAll=false, 이유는 2번의 2027-01-01 항목). 최근 며칠 안의 시점으로 되돌릴 때 씁니다. 2026-12-27 이전 것은 VPS `/srv/cosmos/simplebackups`에 있습니다.
2. 매일 전체 백업(mainpc): 예약 작업 `cosmos-backup`이 매일 05:00에 `E:\cosmos-server\backup-tools\server\backup-to-vps.py`를 실행합니다(사용자 계정 S4U, 로그인 없이 돎).
   - 하는 일: snapshot.ps1이 Chunky를 멈추고 저장을 끈 뒤 서버 폴더를 tar 하나로 묶고 저장을 다시 켭니다(2026-12-28에 20.8GB, 저장을 멈춘 시간 51초). 그동안 `.save-off-marker`가 있고, 중간에 죽으면 1번의 감시 스크립트가 저장을 다시 켭니다. 이어서 다른 SSD인 `D:\cosmos-backup`에 복사해 해시를 비교하고(2027-01-02 추가, 1분쯤), 2027-01-05까지만 VPS `/srv/backup-stage`로도 보냅니다(40분쯤).
   - 보관: mainpc `E:\cosmos-backup-stage`에 최근 3개, `D:\cosmos-backup`에 최근 3개, VPS에 최근 3개(2027-01-05까지). VPS가 끝나면 집 밖 사본은 없습니다.
   - 결과: `E:\cosmos-backup-stage\backup-status.json`의 `success`(D: 사본까지 확인되면 true), `completedAt`, `archive`, `bytes`, `second`, `vps`(실패해도 success는 true), `warning`. 실패하면 `error`에 이유가 있습니다.
   - 손으로 한 번 더 백업하려면 `(Get-ScheduledTask cosmos-backup).State`가 Running이 아닌지 보고 `Start-ScheduledTask cosmos-backup`을 한 번만 실행합니다. 백업 파일을 손으로 지우지 않습니다.
   - 등록은 `install-mainpc-backup.ps1`로 했습니다. 저장소의 snapshot.ps1, backup-to-vps.py, tools/rcon.py를 고치면 `E:\cosmos-server\backup-tools`의 실행 사본도 함께 바꾸고 해시를 비교합니다.
3. NAS: VPS의 `push-nas.sh`(`cosmos-nas-push.timer`, 매일 07:10 전후)가 `/srv/backup-stage`의 가장 최근 `cosmos-server-YYYYMMDD-HHMMSS.tar`와 `.sha256`을 집 NAS(ipTIME NAS4dual)의 WebDAV 폴더 `cosmos-mc`로 올립니다. `.partial`로 올리고 크기를 확인한 뒤 이름을 바꿉니다. 최근 3개에 더해 최근 4주의 주마다 1개, 최근 3달의 달마다 1개를 남깁니다(2026-12-07 주인 결정, 약 2달 전까지 복원 가능). 결과는 VPS `/srv/backup-stage/nas-push-status.json`이고, archive 날짜가 하루 넘게 그대로면 보고합니다.
   - 로그인 정보와 주소는 VPS의 `/root/.config/cosmos-nas/`(권한 0600)에만 있고, 출력하거나 복사하지 않습니다. 바꿀 때는 주인이 `/srv/cosmos-ops/set-nas-password.sh admin`을 직접 실행합니다. NAS 주소는 공개 저장소와 디스코드에 쓰지 않습니다. NAS와 공유기 설정은 주인에게 묻고 바꿉니다.
   - mainpc와 minipc의 SSH 세션과 예약 작업(S4U)은 NAS 공유 폴더에 접근하지 못합니다(저장된 자격 증명을 못 씀). 그래서 VPS를 거칩니다. VPS를 해지하면 NAS로 가는 길과 집 밖 사본이 함께 없어지니, 해지하기 전에 주인과 새 방법을 정합니다.
   - NAS의 `cosmos-backup` 폴더는 Iris 봇 백업이니 섞지 않습니다.

- tar 내용: 서버 폴더 전체(오래된 백업과 로그 제외, Windows용 jdk 포함)와 `.sha256`.
- 풀기: 먼저 `Get-FileHash` 또는 `sha256sum`으로 .sha256 값과 비교한 뒤 `tar -xf cosmos-server-....tar -C <새 폴더>`(Windows 10 이상과 Ubuntu 모두 tar 내장).
- 폴더째 복사하지 않고 tar 하나로 두는 이유: ipTIME NAS가 SMB로 일부 폴더 목록을 잘못 보여 줘서, 폴더째 복사한 백업에서 파일이 빠졌습니다.
- minipc의 `C:\cosmos-mc\ops`(offsite-backup.ps1)는 2026-12-07까지 쓰던 방식입니다. minipc 디스크가 작아 다시 쓰지 않습니다.

## 3-1. 장애 대응

- 서버가 계속 켜졌다 꺼짐: `console-hidden.log`에 `Starting server...`가 1시간 안에 3번 넘게 나오면 `NO_AUTOSTART`를 만들고 server-stop.ps1, `crash-reports`의 최신 파일과 latest.log 끝부분을 보고합니다. 직전에 바꾼 파일이 있으면 되돌린 뒤 NO_AUTOSTART를 지웁니다.
- 서버가 멈춤: 감시 스크립트가 30분 안에 java를 끕니다. watchdog.log에 기록이 반복되면 보고합니다.
- 월드 손상(청크가 깨짐, 접속하면 튕김): 백업으로 복원합니다(2026-12-13 주인이 미리 승인, 복원한 시점을 보고). 순서: 접속자 0명 확인, NO_AUTOSTART, server-stop.ps1, `Rename-Item E:\cosmos-server cosmos-server.bad-<날짜>`, `New-Item -ItemType Directory E:\cosmos-server` 후 바로 `New-Item E:\cosmos-server\NO_AUTOSTART`(NO_AUTOSTART는 이름을 바꾼 옛 폴더로 따라가므로, 새 폴더에 다시 만들지 않으면 푸는 도중 감시 스크립트가 서버를 켭니다), 해시를 확인한 최신 tar를 새 `E:\cosmos-server`에 풀기, SimpleBackups에 더 최근 시점이 있으면 그 zip의 world로 교체(전체 zip을 먼저 풀고, 그 뒤 바뀐 파일 zip을 덮어씀), NO_AUTOSTART 지우기, schtasks /run.
- 디스크: 매주 남은 공간을 봅니다. mainpc C:와 minipc C:는 50GB, mainpc E:는 150GB, VPS는 60GB 아래면 보고합니다.
- 정전: 두 PC가 전기가 돌아오면 스스로 켜지려면 BIOS의 "전원 복구 시 켜짐" 설정이 필요합니다(주인이 해야 하는 일, 아직 확인 안 됨). PC가 켜지지 않으면 집에 있는 사람에게 전원 버튼을 부탁하도록 주인에게 알립니다.

## 4. mainpc가 죽었을 때 (VPS에서 켬)

2027-01-05부터는 켤 VPS가 없으므로 4-1을 하지 않습니다. 켜기 신호를 보내 보고, 안 되면 집에 있는 사람이 전원 버튼을 눌러 줄 수 있는지 주인에게 묻습니다.

- 판단 기준: mainpc가 48시간 동안 응답하지 않으면 주인에게 묻고, 72시간 동안 답이 없으면 VPS에서 켭니다. 월드는 마지막 백업 시점으로 돌아가므로 디스코드에 그 시각을 알립니다.
- 먼저 minipc에서 `python C:\cosmos-mc\iris\wake-mainpc.py`로 켜기 신호를 보내고 3분 기다립니다(PC가 그냥 꺼져 있던 경우에만 켜집니다. 신호가 mainpc까지 가는 것은 2026-12-28에 확인했지만 메인보드 설정에 따라 켜지지 않을 수 있음). 그래도 응답이 없으면 집에 있는 사람이 mainpc 전원 버튼을 눌러 줄 수 있는지 주인에게 묻습니다. PC가 켜지면 서버는 스스로 켜집니다.

### 4-1. 순서 (minipc에서)
1. `ssh cosmos-vps 'ls -l /srv/backup-stage'`로 최신 `cosmos-server-<시각>.tar`와 `.sha256`을 확인합니다.
2. `ssh cosmos-vps 'bash /srv/cosmos-ops/migrate-in.sh /srv/backup-stage/cosmos-server-<시각>.tar'`. 해시를 확인하고, 예전 `/srv/cosmos`를 `/srv/cosmos-before-<시각>`으로 남기고, 새로 풀어 서비스를 켭니다. 마지막 줄 `MIGRATE_IN={"ok":1,...}`과 퀘스트 수를 확인합니다. 2026-12-27에 mainpc가 만든 20.7GB 백업을 VPS의 별도 폴더에서 풀어 켜 봤을 때 접속 가능까지 5분 30초 걸렸고 퀘스트 432개가 맞았습니다.
3. VPS에 맞게 낮추고 다시 켭니다: `sed -i -e 's/^view-distance=.*/view-distance=7/' -e 's/^simulation-distance=.*/simulation-distance=5/' /srv/cosmos/server.properties; sed -i 's/^sub_level_substeps_per_tick = .*/sub_level_substeps_per_tick = 1/' /srv/cosmos/config/sable-server.toml; systemctl restart cosmos`.
4. 접속 주소: pack/pack.json의 `"server"`를 `mc.dalbitnest.com`(VPS를 가리킴)으로 바꾸고 packVersion과 changelog를 고친 뒤 `python tools/pack.py build`, 커밋, 푸시합니다. 긴급 이전 때의 이 변경은 주인 승인 없이 해도 됩니다.
5. 디스코드에 새 서버로 옮겼다는 안내와, 게임을 끄고 런처에서 플레이를 다시 누르면 접속된다는 안내를 올립니다. Iris 예약 지시문은 minipc에서 `python C:\cosmos-mc\iris\swap-to-vps.py`로 VPS용으로 바꿉니다.
6. mainpc가 다시 살아나면 서버도 저절로 켜집니다. 바로 `E:\cosmos-server\NO_AUTOSTART`를 만들고 server-stop.ps1로 끕니다. 그때는 VPS 쪽 월드가 최신입니다. mainpc로 되돌릴 때는 VPS를 끄고 `/srv/cosmos`를 새 tar로 묶어 받아 옵니다.
- 서비스가 enabled가 되면 VPS의 06:00 백업과 07:10 NAS 업로드가 스스로 이어집니다. VPS에서 켜 둔 동안 `/stop`은 30초 뒤 다시 켜집니다.

### 4-2. VPS도 새로 만들어야 할 때 (주인 도움 필요)
- Ubuntu 24.04 VPS에 minipc `~/.ssh/cosmos_contabo.pub` 공개 키를 넣어야 합니다. 주인이 호스팅 패널에서 넣거나, 직접 접속해 `~/.ssh/authorized_keys`에 등록합니다. root 비밀번호나 개인 키를 AI 채팅에 붙이지 않습니다.
- `scp server/vps/setup-vps.sh root@<IP>:/root/` 후 `bash /root/setup-vps.sh`, 백업 tar와 `.sha256`을 `/srv/backup-stage`로 보낸 뒤 4-1의 2부터 합니다. `/srv/cosmos/config/packetfixer.properties`에 timeout=180인지 확인합니다.

### 4-3. 집 인터넷 주소(IP)가 바뀌었을 때
- 증상: mainpc에서는 25565가 열려 있는데 바깥(VPS)에서 `stellaris.kro.kr`로 접속되지 않습니다.
- 확인(IP를 출력하지 않음): COSMOS 대시보드 주소는 집 IP를 저절로 따라갑니다(주소는 이 공개 저장소에 적지 않음, Iris 기억의 도메인 항목). minipc에서 python `socket.gethostbyname`으로 `stellaris.kro.kr`과 대시보드 주소가 같은 IP로 풀리는지 비교합니다. 다르면 집 IP가 바뀐 것이고, 같은데 접속이 안 되면 공유기나 인터넷 문제입니다.
- 바로 할 일(주인 없이 됨): VPS가 접속을 집으로 넘기게 합니다. `ssh cosmos-vps 'systemd-run --unit=mc-relay --socket-property=ListenStream=25565 /usr/lib/systemd/systemd-socket-proxyd <대시보드 주소>:25565'`를 실행하고, pack.json의 `"server"`를 `mc.dalbitnest.com`으로 바꿔 푸시합니다. 2026-12-27에 시험 포트로 확인했습니다. 도쿄를 거쳐 조금 느리고, VPS를 재부팅하면 사라지니 다시 실행합니다. 끄기는 `systemctl stop mc-relay.socket mc-relay.service`.
- 근본 해결: 주인에게 Cloudflare의 `mc` 기록을 대시보드와 같은 대상(CNAME, DNS only)으로 바꿔 달라고 부탁합니다. 그 뒤로는 `mc.dalbitnest.com`이 집 IP를 저절로 따라가므로 중계를 끄고 이 주소를 계속 씁니다.
- Iris에게는 Cloudflare와 내도메인.한국(`stellaris.kro.kr`) 권한이 없습니다.

## 5. 정기 작업

- 매일(예약 08:00): 포트 25565와 바깥 접속, `watchdog.log` 새 기록, 백업(`backup-status.json`)과 NAS 업로드 결과, mainpc가 다시 시작됐는지를 봅니다. 이상만 보고합니다.
- 매주(예약 월요일 05:00): 위 내용과 함께 2-2 사전 생성 점검, 3-1 디스크 점검, latest.log의 `Can't keep up` 빈도, crash-reports를 봅니다. 푸시하지 않은 퀘스트 커밋이 남아 있으면 2번 순서로 서버에 반영한 뒤 푸시합니다.
- 매주: `E:\cosmos-server\console-hidden.log`(서버 콘솔 출력, 재시작 루프가 계속 덧붙임, 하루 약 12MB)가 1GB를 넘으면, 다음 점검 재시작 때 서버가 완전히 꺼진 상태에서 `console-hidden.log.old`로 이름을 바꿉니다(예전 .old는 지움). 켜져 있는 동안에는 파일이 잠겨 있어 바꿀 수 없습니다. 백업 tar에서는 빠져 있습니다.
- 매달 1일(예약 04:00): IRIS_PROMPT 5번의 퀘스트 추가. 3, 6, 9, 12월에는 새 장을 시작합니다.
- Iris 예약: 매일 점검과 주간 점검은 Iris가 고정 주기(`every`)로 반복합니다. 지시문은 등록할 때 그대로 저장되므로, minipc의 `C:\cosmos-mc\iris\mc-*.md`를 고치면 `node scripts/schedule-iris.js`로 새로 등록하고 옛 예약을 `--cancel`로 취소합니다(2026-12-27에 이렇게 바꿈). 매달 퀘스트 예약(mc-monthly-quest.md)은 한 번짜리이고, 다음 회차까지 30일 이하로 남았을 때 매일 점검이나 주간 점검이 등록합니다. 예약 등록은 Iris 실행 안에서만 됩니다(IRIS_RUN_NONCE). mainpc용과 VPS용 지시문은 같은 폴더의 `mc-*.mainpc.md`, `mc-*.vps.md`입니다.
