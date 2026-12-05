# cosmos 서버 운영과 이전 안내 (Iris용)

주인은 2026-12-06부터 약 20개월 동안 휴대폰으로만 연락할 수 있습니다. 이 문서만 보고 혼자 진행할 수 있게 썼습니다. 확실하지 않으면 멈추고 디스코드로 주인에게 묻습니다. IRIS_PROMPT의 절대 규칙(접속자 0명일 때만 재시작, `ftbquests reload` 금지, 비밀 정보 공개 금지)이 여기에도 그대로 적용됩니다.

## 1. 지금 상태 (2026-12-06)

- 서버: 집 PC(mainpc)의 `C:\cosmos-server`에서 돌아갑니다. Windows, 포트 25565, RCON 127.0.0.1:25598(비밀번호는 server.properties의 rcon.password).
  예전 위치(Claude 세션 폴더의 testserver)는 옮기기 전 사본입니다. MOVED.txt가 있고 시작 스크립트 이름을 바꿔 두었으니 쓰지 않습니다.
- 자동 시작: 예약 작업 `cosmos-server`(SYSTEM 계정)가 부팅 1분 뒤와 10분마다 `server-watchdog.ps1`을 실행합니다. 서버가 꺼져 있으면 켭니다. 로그인하지 않아도 됩니다.
  - 서버를 일부러 꺼 둘 때(점검)는 먼저 `C:\cosmos-server\NO_AUTOSTART` 파일을 만들고, 끝나면 지웁니다. 이 파일이 없으면 10분 안에 서버가 다시 켜집니다.
  - 서버 프로세스가 SYSTEM으로 돌기 때문에 끄기(server-stop.ps1)와 작업 실행(`schtasks /run /tn cosmos-server`)은 관리자 권한 셸에서 해야 합니다. 관리자 계정으로 SSH 접속한 셸은 관리자 권한입니다.
  - 방화벽: `cosmos-server java TCP/UDP` 규칙이 C:\cosmos-server\jdk\bin\java.exe를 허용합니다. 서버 폴더를 또 옮기면 `setup-autostart.ps1`을 관리자 권한으로 다시 실행합니다.
- 켜기: `server-start.ps1`(창 없이 켜고, 꺼지면 10초 뒤 다시 켬). 끄기: `server-stop.ps1`.
- 친구 접속 주소: pack/pack.json의 `"server"` 값(현재 stellaris.kro.kr, 집 회선).
- 새 호스팅: Contabo VPS 8(24GB RAM, Ubuntu)을 주문했고 본인 확인 대기 중입니다. 개통되면 IP와 root 비밀번호가 주인 메일로 옵니다.
- 도메인: dalbitnest.com(Cloudflare). 서버용으로 `mc.dalbitnest.com`을 쓰기로 했고 아직 만들지 않았습니다.

## 2. 반영 기록과 서버 파일 바꾸는 순서

- 2026-12-06 05:28: 팩 1.1.14~1.1.16의 서버 쪽 변경을 반영하고 main에 푸시했습니다(deploy-pending.ps1).
  쓰레기 칸(TrashSlot), 퀘스트 27장 408개, 철 이상 코인 주조 금지, 사망 모드 1.0.6(경험치 절반), 스킬트리 데이터팩.
- 문제가 생기면: mods-removed 폴더의 cosmos-death-1.0.2.jar를 mods로 되돌리고 cosmos-death-1.0.6.jar와 trashslot jar를 빼면 이전 상태입니다(이전 퀘스트와 스킬 파일은 3번의 첫 백업 tar 안에 있습니다).
- 앞으로 서버 파일을 바꿀 때 순서:
  1. 접속자 0명 확인(`list`)
  2. NO_AUTOSTART 만들기
  3. server-stop.ps1(관리자 셸)
  4. 파일 교체
  5. NO_AUTOSTART 지우기
  6. `schtasks /run /tn cosmos-server` 또는 10분 기다림
  7. 로그 확인. 아래 두 가지를 봅니다.
     - `Loaded ... chapters, ... quests` 줄
     - `puffish_skills ... loaded successfully`. 데이터팩 파일 하나만 틀려도 스킬트리 전체가 안 뜹니다.
- 서버에서 정상 동작을 확인한 뒤에만 main에 푸시합니다. 서버보다 먼저 main에 올리면 친구들 접속이 어긋날 수 있습니다.
- 2026-12-06 08:17: 서버 상점을 넣고 `/lcterminal` 명령을 켰습니다(서버 재시작). 이어서 Chunky 사전 생성을 시작했고, 08:33에 범위를 오버월드 반경 8000(중심 0,0)과 네더 반경 2000으로 넓혔습니다(2-2 참고).
  Chunky가 도는 동안 접속자가 렉을 호소하면 `chunky pause`, 한가할 때 `chunky continue`. 서버가 재시작되면 작업이 멈추니(continueOnRestart=false) `chunky continue`로 이어 갑니다. 진행은 `chunky progress`.
- 상점 이전 설정 사본: `config\lightmanscurrency\PersistentTraders.json.bak-20261206`, `config\lightmanscurrency-server.txt.bak-20261206`.

## 2-1. 서버 상점 (Lightman's Currency 영구 상점)

- 원본: 저장소 `tools/gen_shop.py`. 상품, 개수, 가격(구리 코인 단위), 하루 제한을 이 파일에서 고칩니다. 파일을 직접 손으로 고치지 않습니다.
- 만들기: `python tools/gen_shop.py C:\cosmos-server\config\lightmanscurrency\PersistentTraders.json`
- 반영: 접속자 0명일 때 서버 콘솔(RCON)에서 `lcconfig reload` 또는 서버 재시작. 로그에 `Successfully loaded persistent trader 'cosmos_general'`, `'cosmos_buyer'`가 나와야 하고 `Error parsing item trade`가 없어야 합니다.
- 상점 ID(cosmos_general, cosmos_buyer)는 바꾸지 않습니다. 바꾸면 하루 제한 기록이 초기화됩니다.
- 플레이어는 거래 단말기(블록 또는 휴대용, 제작 가능)나 `/lcterminal` 명령으로 상점을 엽니다. `/lcterminal`은 `config\lightmanscurrency-server.txt`의 `lcterminalCommand=true`로 켜 두었습니다(저장소에는 없는 서버 설정입니다).
- 가격 기준: 구리 코인 1개는 주조기에서 구리 주괴 1개로 만듭니다. 철 코인 = 구리 10개, 금 코인 = 구리 100개. 퀘스트 전체 보상은 한 사람당 약 구리 24만 개어치입니다.
  - 잡화점(cosmos_general): 코인을 쓰는 곳입니다. 진행을 건너뛰게 하는 물건(보스 전리품, 네더라이트, 겉날개, 수선 등)은 팔지 않습니다.
  - 매입소(cosmos_buyer): 농작물과 몹 전리품을 소량의 코인으로 삽니다. 거래마다 한 사람당 하루 2번까지라 무한 돈벌이가 되지 않습니다.

## 2-2. 사전 생성 단계 확대 (Iris 담당)

플레이어가 비행기로 빨리 멀리 가기 때문에, 아직 생성되지 않은 땅 위를 날면 서버가 버벅입니다. 미리 만들어 두는 범위를 플레이어가 가는 만큼 단계적으로 넓힙니다.

- 현재(2026-12-06): 오버월드 정사각형 반경 8000(중심 0,0, X와 Z 모두 -8000~8000), 네더 반경 2000. 그 전에 오버월드 반경 1500(중심 64,-192)은 이미 생성되어 있었습니다.
- 매주 정기 점검 때 아래를 실행해 실제로 생성된 땅이 어디까지 갔는지 봅니다. 1MB가 넘는 지역 파일만 셉니다. 작은 파일은 탐험가 나침반이 구조물을 찾느라 남긴 빈 기록이라 무시합니다.
  ```powershell
  Get-ChildItem C:\cosmos-server\world\region -Filter 'r.*.mca' | Where-Object Length -gt 1MB | ForEach-Object {
      if ($_.Name -match '^r\.(-?\d+)\.(-?\d+)\.mca$') { [Math]::Max([Math]::Abs([int]$Matches[1]*512+256), [Math]::Abs([int]$Matches[2]*512+256)) }
  } | Measure-Object -Maximum
  ```
- 넓히는 기준: 위 최댓값이 현재 반경의 75%를 넘으면 반경을 2000 늘립니다. 네더는 오버월드 반경의 4분의 1로 맞춥니다.
- 넓히는 방법(접속자 0명일 때, 새벽 권장, RCON):
  `chunky world minecraft:overworld` → `chunky shape square` → `chunky center 0 0` → `chunky radius <새 반경>` → `chunky start`.
  이미 생성된 곳은 건너뛰니 처음부터 다시 만들지 않습니다. 진행은 `chunky progress`. 도중에 누가 접속해 렉을 호소하면 `chunky pause`, 나가면 `chunky continue`.
  서버가 재시작되면 이어서 돕니다(config/chunky/config.json의 continueOnRestart=true). 매일 백업은 도는 동안 Chunky를 잠깐 멈췄다가 다시 이어 줍니다.
- 한도: 주인 승인 없이 오버월드 반경 10000을 넘기지 않습니다. 백업 한 개가 대략 "월드 크기 + 2GB"이고, minipc에 백업 2개가 들어가야 합니다.
  넓히기 전에 minipc 남은 공간이 (예상 백업 크기 × 2 + 10GB)보다 큰지 확인합니다. 1청크는 약 11KB라서 반경 R의 오버월드는 약 (2R/16)² × 11KB입니다(R=10000이면 약 17GB).
- 넓힌 다음 날 `C:\cosmos-mc\backup-status.json`이 success이고 크기가 예상과 비슷한지 확인하고 디스코드에 보고합니다(새 반경, 걸린 시간, 백업 크기).

## 3. 백업 위치

- NAS: `\\192.168.0.29\nas\cosmos-mc\` (집 PC에서는 Z:\cosmos-mc). NAS의 `cosmos-backup` 폴더는 Iris 봇 백업이니 섞지 않습니다.
- minipc: `C:\cosmos-mc\`
- 자동 외부 백업: minipc의 작업 스케줄러 `COSMOS Minecraft offsite backup`이 매일 06:10(한국 시각)에 실행됩니다. 사용자 계정 S4U 방식으로 로그인 없이 실행하고, 기존 SSH 키로 mainpc에 접속합니다.
  - 실행 파일: `C:\cosmos-mc\ops\offsite-backup.ps1`, 연결 설정: 같은 폴더의 `offsite-backup.local.json`(Git 제외).
  - 메인 PC 실행 사본: `C:\cosmos-server\backup-tools\server\snapshot.ps1`, `backup-tools\tools\rcon.py`. 저장소의 미커밋 파일에 의존하지 않습니다. 소스를 고치면 실행 사본도 함께 갱신하고 해시를 비교합니다.
  - 결과: `C:\cosmos-mc\backup-status.json`의 `success`, `completedAt`, `archive`, `nas`를 확인합니다. 실패하면 작업 스케줄러 `LastTaskResult`가 0이 아닙니다.
  - 메인 PC의 `C:\cosmos-backup-stage`에 스냅샷을 만들고 minipc로 복사해 SHA256을 대조합니다. 메인 PC 스테이징에는 최근 3개, minipc에는 최근 2개를 보관합니다(월드가 커져서 2개로 줄였고, 공간이 모자라면 새 파일을 받기 전에 가장 오래된 것부터 지웁니다. 최신 1개는 항상 남깁니다). minipc 보관 개수는 `offsite-backup.local.json`에 `"keep": 3`처럼 적어 바꿀 수 있습니다. 성공 파일은 `.tar`, 전송 중 파일은 `.partial`입니다.
  - NAS도 접근 가능할 때 복사합니다. SSH 세션의 NAS 인증은 대화형 로그인과 달라서 `nas=unavailable`일 수 있습니다. 이때 minipc 백업 성공과 NAS 복사 성공을 혼동하지 않습니다.
  - 메인 PC가 꺼져 있으면 새 백업을 만들 수 없습니다. 예약 실패 후에는 기존에 성공한 백업을 사용합니다.
- 내용: `cosmos-server-YYYYMMDD-HHMMSS.tar`(서버 폴더 전체를 묶은 파일 하나, 오래된 백업과 로그 제외, Windows용 jdk 포함)와 `.sha256`, `extras\`(TrashSlot jar), `SERVER_PATH.txt`, 이 문서, IRIS_PROMPT.md. 예전 백업은 분까지만 표기되어 있습니다.
- 폴더째 복사하지 않고 tar 하나로 둡니다. ipTIME NAS가 SMB로 일부 폴더 목록을 잘못 보여 줘서, 폴더째 복사한 백업은 빠진 파일이 생겼습니다.
- 풀기: `tar -xf cosmos-server-....tar -C <새 폴더>` (Windows 10 이상과 Ubuntu 모두 tar 내장). 풀기 전 `Get-FileHash` 또는 `sha256sum`으로 .sha256 값과 비교합니다.
- 새로 뜨기(집 PC에서, 서버를 끄지 않음. save-off로 잠깐 저장을 멈춘 채 묶습니다):
  `powershell -NoProfile -ExecutionPolicy Bypass -Command "& '<저장소>\server\snapshot.ps1' -Server 'C:\cosmos-server' -Dest @('Z:\cosmos-mc')"`
  최근 3개만 남깁니다. minipc로는 그 뒤 `scp Z:\cosmos-mc\cosmos-server-*.tar* minipc:C:/cosmos-mc/`로 보내고 오래된 것은 지웁니다.
  -Dest 목록은 `-File`로 넘기면 하나로 붙어 버리니 위처럼 `-Command`로 부릅니다.
- 첫 백업: cosmos-server-20261206-0518.tar (2.3GB, SHA256 AF7E6C7F…445F).

## 4. 집 PC가 꺼졌을 때

먼저 다시 켤 수 있는지 봅니다(정전 뒤 자동 부팅 등). 켜졌으면 서버만 켭니다. 집 PC를 못 살리면 VPS로 옮깁니다. 이때 월드는 마지막 백업 시점으로 돌아가므로 디스코드에 그 시각을 알립니다.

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
- 가장 빠른 방법: pack/pack.json의 `"server"`를 VPS IP로 바꾸고 packVersion을 올린 뒤 `python tools/pack.py build`, 커밋, 푸시. 런처가 다음 실행 때 새 주소를 받습니다.
- 도메인으로 하려면 Cloudflare에서 `mc` A 레코드(VPS IP, 프록시 끔, 회색 구름)를 만들고 `"server"`를 `mc.dalbitnest.com`으로 바꿉니다. Cloudflare 권한이 없으면 주인에게 부탁합니다.
- 디스코드에 새 주소와 "런처를 다시 켜 달라"는 안내를 올립니다.

### 4-4. VPS 운영
- 재시작: `systemctl restart cosmos`(접속자 0명일 때만). 끄기: `systemctl stop cosmos`.
- 서버 안의 SimpleBackups가 자동 백업합니다. 디스크가 150GB이니 `config/simplebackups-common.toml`의 최대 용량을 40GB 정도로 둡니다.
- 집 PC 백업과 달리 VPS 백업은 VPS 안에만 있습니다. 한 달에 한 번 최신 백업 zip을 minipc나 NAS로 받아 둡니다.

## 5. 정기 작업 (권장)
- 매일 1회: 집 PC 서버가 켜져 있는지 확인(포트 25565 연결). 자동 시작 작업이 있으니 10분 넘게 꺼져 있으면 원인(logs, crash-reports, 남아 있는 NO_AUTOSTART)을 봅니다.
- 주 1회: minipc의 `backup-status.json`과 예약 작업 결과를 확인합니다. 자동 백업은 매일 실행됩니다. NAS가 계속 unavailable이면 사용자 세션에서 수동 복사하거나 별도 NAS 인증 구성을 승인받습니다.
