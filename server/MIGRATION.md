# cosmos 서버 운영과 이전 안내 (Iris용)

주인은 2026-12-06부터 약 20개월 동안 휴대폰으로만 연락할 수 있습니다. 이 문서만 보고 혼자 진행할 수 있게 썼습니다. 확실하지 않으면 멈추고 디스코드로 주인에게 묻습니다. IRIS_PROMPT의 절대 규칙(접속자 0명일 때만 재시작, `ftbquests reload` 금지, 비밀 정보 공개 금지)이 여기에도 그대로 적용됩니다.

## 1. 지금 상태 (2026-12-06)

- 서버: 집 PC(mainpc)에서 돌아갑니다. Windows, 포트 25565, RCON 127.0.0.1:25598(비밀번호는 서버 폴더 server.properties의 rcon.password).
- 서버 폴더 위치: `SERVER_PATH.txt`(백업 폴더 안)에 적혀 있습니다. 집 PC에서 서버 폴더가 옮겨지면 이 파일도 고칩니다.
- 켜기: 서버 폴더의 `server-start.ps1` (창 없이 켜고, 꺼지면 10초 뒤 다시 켬). 끄기: `server-stop.ps1`.
- 친구 접속 주소: pack/pack.json의 `"server"` 값(현재 stellaris.kro.kr, 집 회선).
- 새 호스팅: Contabo VPS 8(24GB RAM, Ubuntu)을 주문했고 본인 확인 대기 중입니다. 개통되면 IP와 root 비밀번호가 주인 메일로 옵니다.
- 도메인: dalbitnest.com(Cloudflare). 서버용으로 `mc.dalbitnest.com`을 쓰기로 했고 아직 만들지 않았습니다.

## 2. 아직 서버에 반영하지 않은 변경 (브랜치 pending-deploy)

main보다 커밋 3개 앞선 `pending-deploy` 브랜치에 있습니다. 팩 1.1.14~1.1.16입니다.
- 쓰레기 칸 모드(TrashSlot), 퀘스트 6장 추가(총 27장 408개), 철 이상 코인 주조 금지
- 사망 모드 1.0.6(경험치 절반만 잃음, 배낭과 셜커 상자 속 내구도와 코인 패널티)
- 스킬트리 데이터팩(전투, 채광, 생활, 탐험)

반영 순서(접속자 0명일 때, 한 번에):
1. 집 PC 저장소에서 `git fetch origin && git checkout pending-deploy`.
2. `powershell -NoProfile -ExecutionPolicy Bypass -File server\deploy-pending.ps1 -Server <서버 폴더> -TrashJar <백업 폴더>\extras\trashslot-neoforge-1.21.1-21.1.11.jar`
   접속자가 있으면 스크립트가 스스로 멈춥니다. 서버를 끄고 파일만 바꾸며, 다시 켜지는 않습니다.
3. 서버를 켭니다. 로그(logs\latest.log)에서 확인합니다.
   - `Loaded 27 chapters, 408 quests` 비슷한 줄
   - `puffish_skills` 관련 오류가 없는지(데이터팩 파일 하나만 틀려도 스킬트리 전체가 안 뜹니다)
4. 서버가 정상으로 켜진 것을 확인한 뒤에만 `pending-deploy`를 main에 합치고 푸시합니다(`git checkout main && git merge --ff-only pending-deploy && git push`). 그래야 친구 런처가 같은 버전(1.1.16)을 받습니다. 서버보다 먼저 main에 올리면 친구들 접속이 어긋날 수 있습니다.
5. 문제가 생기면: mods-removed 폴더의 cosmos-death-1.0.2.jar를 mods로 되돌리고 cosmos-death-1.0.6.jar와 trashslot jar를 빼면 이전 상태입니다(퀘스트와 스킬의 이전 파일은 3번의 첫 백업 tar 안에 있습니다).

## 3. 백업 위치

- NAS: `\\192.168.0.29\nas\cosmos-mc\` (집 PC에서는 Z:\cosmos-mc). NAS의 `cosmos-backup` 폴더는 Iris 봇 백업이니 섞지 않습니다.
- minipc: `C:\cosmos-mc\`
- 내용: `cosmos-server-YYYYMMDD-HHMM.tar`(서버 폴더 전체를 묶은 파일 하나, 오래된 백업과 로그 제외, Windows용 jdk 포함)와 `.sha256`, `extras\`(TrashSlot jar), `SERVER_PATH.txt`, 이 문서, IRIS_PROMPT.md.
- 폴더째 복사하지 않고 tar 하나로 둡니다. ipTIME NAS가 SMB로 일부 폴더 목록을 잘못 보여 줘서, 폴더째 복사한 백업은 빠진 파일이 생겼습니다.
- 풀기: `tar -xf cosmos-server-....tar -C <새 폴더>` (Windows 10 이상과 Ubuntu 모두 tar 내장). 풀기 전 `Get-FileHash` 또는 `sha256sum`으로 .sha256 값과 비교합니다.
- 새로 뜨기(집 PC에서, 서버를 끄지 않음. save-off로 잠깐 저장을 멈춘 채 묶습니다):
  `powershell -NoProfile -ExecutionPolicy Bypass -Command "& '<저장소>\server\snapshot.ps1' -Server '<서버 폴더>' -Dest @('Z:\cosmos-mc')"`
  최근 3개만 남깁니다. minipc로는 그 뒤 `scp Z:\cosmos-mc\cosmos-server-*.tar* minipc:C:/cosmos-mc/`로 보내고 오래된 것은 지웁니다.
  -Dest 목록은 `-File`로 넘기면 하나로 붙어 버리니 위처럼 `-Command`로 부릅니다.
- 첫 백업: cosmos-server-20261206-0518.tar (2.3GB, SHA256 AF7E6C7F…445F).

## 4. 집 PC가 꺼졌을 때

먼저 다시 켤 수 있는지 봅니다(정전 뒤 자동 부팅 등). 켜졌으면 서버만 켭니다. 집 PC를 못 살리면 VPS로 옮깁니다. 이때 월드는 마지막 백업 시점으로 돌아가므로 디스코드에 그 시각을 알립니다.

### 4-1. VPS 접속 준비 (주인 도움 한 번 필요)
- SSH 키: minipc의 `~/.ssh/cosmos_contabo`(개인 키), `.pub`(공개 키). 공개 키는 `ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIBCj418YoK0pMBUEGUSxcUJpmMa9fzPpTtQnR8sP5Xzl cosmos-server`.
- 주인이 VPS IP와 root 비밀번호로 한 번 키를 넣어야 합니다. 주인에게 아래 둘 중 하나를 부탁합니다.
  - Contabo 패널에서 이 공개 키를 넣고 OS 재설치(Ubuntu 24.04), 또는
  - root 비밀번호를 Iris에게 직접 전달 → Iris가 `ssh-copy-id -i ~/.ssh/cosmos_contabo.pub root@<IP>` 실행.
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
- 매일 1회: 집 PC 서버가 켜져 있는지 확인(포트 25565 연결). 꺼져 있으면 server-start.ps1.
- 주 1회: snapshot.ps1로 NAS 백업을 새로 뜨고, minipc에도 복사합니다.
