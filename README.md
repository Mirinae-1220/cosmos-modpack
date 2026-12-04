# cosmos 모드팩

Minecraft 1.21.1 · NeoForge 친구 서버용 모드팩과 전용 런처입니다. 모험·보스·RPG와 농사·요리·집 꾸미기를 함께 즐기는 구성이고, 한국어 퀘스트북(7장, 퀘스트 70개)이 들어 있습니다.

## 친구들: 설치하고 플레이하기

1. [Releases](https://github.com/Mirinae-1220/cosmos-modpack/releases/latest)에서 `cosmos.exe`를 받아 실행합니다.
   - "Windows의 PC 보호" 창이 뜨면 **추가 정보 → 실행**을 누릅니다. 서명 비용이 드는 인증서를 쓰지 않은 개인 프로그램이라 뜨는 경고입니다.
2. 런처가 알아서 Prism Launcher, Java 21(Eclipse Temurin), 모드(약 590MB)를 받습니다. 처음엔 몇 분 걸립니다.
   - 바탕화면과 시작 메뉴에 `cosmos` 바로 가기가 생깁니다. 다음부터는 그걸로 켜면 됩니다.
3. **처음 한 번만** Microsoft 계정 로그인이 필요합니다. '플레이'를 누르면 안내가 나오고 Prism 창이 열립니다. 거기서 로그인한 뒤 Prism 창을 닫고 다시 '플레이'를 누르세요.
4. 이후에는 cosmos를 켤 때마다 모드가 자동으로 최신 상태로 맞춰집니다.

| 화면 | 하는 일 |
|---|---|
| SERVER.SYS | 서버 켜짐/꺼짐, 접속자 수와 이름 (20초마다 갱신) |
| NOTICE.TXT | 관리자 공지와 최근 모드 업데이트 내역 |
| 플레이 | 게임 실행. 처음이면 로그인 창을 띄우고, 로그인이 끝나면 알아서 게임까지 이어짐. 게임 창이 뜨면 런처는 자동으로 닫힘 |
| 설정 | 메모리, 게임 창 크기, 서버 자동 접속, 셰이더(Complementary Reimagined) 켜기, 계정 관리, 파일 복구 |
| 게임 폴더 | 스크린샷, 셰이더팩, 리소스팩 폴더가 있는 곳 |
| 기록 | 진행 기록. 문제가 생기면 '전체 복사'해서 관리자에게 보내기 |

- 설치 위치: `%LOCALAPPDATA%\cosmos` (관리자 권한 필요 없음)
- 직접 넣은 모드(예: 미니맵 대신 다른 클라이언트 모드)는 지우지 않습니다. 팩에서 빠진 모드만 지웁니다.
- 문제가 생기면 `%LOCALAPPDATA%\cosmos\cosmos.log`를 관리자에게 보내 주세요.
- 메모리는 PC 메모리의 절반까지, 최대 8GB를 자동으로 할당합니다.

## 관리자: 모드 추가·업데이트

필요한 것: Python 3, git. 저장소 루트에서 실행합니다.

```
python tools/pack.py list                        모드 목록
python tools/pack.py add <modrinth-slug>         Modrinth 모드 추가 (필수 의존 모드 자동 포함)
python tools/pack.py remove <slug>               모드 제거 (안 쓰게 된 의존 모드도 정리)
python tools/pack.py update                      Modrinth 모드 전부 최신 버전으로
python tools/pack.py update <slug>               특정 모드만 최신 버전으로
python tools/pack.py add-cf <이름> <파일ID> <파일명> [both|client|server]
                                                 CurseForge 전용 모드 추가/교체
python tools/pack.py build                       설정 파일만 바꿨을 때 manifest 다시 만들기
python tools/pack.py notice "공지 내용"            런처 첫 화면 공지 바꾸기 (줄을 바꾸려면 \n 입력)
```

- slug는 Modrinth 주소의 마지막 부분입니다. 예: `modrinth.com/mod/farmers-delight` → `farmers-delight`
- CurseForge 파일ID는 파일 페이지 주소 끝 숫자입니다. 예: `.../files/9650792` → `9650792`. 이름이 같으면 교체됩니다. (현재 CurseForge 모드: ftb-quests, ftb-library, ftb-teams, ftb-ultimine, twilight-forest, iceandfire-ce)
- 명령이 끝나면 팩 버전이 자동으로 올라가고, 바뀐 모드 목록이 런처의 UPDATE.LOG 에 자동으로 기록되며, `manifest.json`이 다시 만들어집니다. 그다음 올리면 끝입니다.

```
git add -A
git commit -m "모드 업데이트"
git push
```

- 친구들 런처: 다음에 cosmos를 켤 때 자동 반영 (GitHub 반영까지 최대 5분 정도 걸릴 수 있음)
- 서버: `run-server.bat`이 서버를 켤 때마다 `server-sync.ps1`로 자동 반영합니다. 매일 재시작을 걸어 두면 그때 반영되고, 바로 반영하려면 서버에서 `stop`을 입력하면 10초 뒤 업데이트 후 다시 켜집니다.
- 퀘스트·설정 파일은 `pack/files/` 아래에 있습니다. `both`는 클라이언트와 서버 모두, `server`는 서버에만 들어갑니다. 고친 뒤 `python tools/pack.py build` 후 올리세요.

### 런처(cosmos.exe) 새 버전 배포

`launcher/` 코드를 고친 뒤 아래 한 줄이면 됩니다. 빌드, GitHub Release 업로드, manifest 갱신, 고친 내용까지 묶은 커밋 1개, push 를 순서대로 합니다. 이미 설치한 친구들의 런처는 다음 실행 때 스스로 새 버전으로 바뀝니다.

```
python tools/pack.py release-launcher 1.0.1 "fix: ~ 수정"
```

순서가 중요해서(새 exe 를 먼저 올리고, 그다음 manifest 로 알림) 직접 하지 말고 이 명령을 쓰세요.

### 주의

- **새 모드는 먼저 시험해 보고 올리세요.** 올리는 순간 모두에게 퍼집니다. 서버가 안 켜지면 `git revert`로 되돌린 뒤 올리면 됩니다.
- **Minecraft 버전(1.21.1)은 바꾸지 마세요.** 월드가 망가질 수 있습니다.
- NeoForge 버전은 `pack/pack.json`의 `neoforge`를 바꾸고 build 하면 런처와 서버가 알아서 새 버전을 설치합니다.
- 이 저장소는 **공개**입니다. `pack/pack.json`의 `server`에 서버 주소를 넣으면 런처가 실행 시 바로 서버에 접속하지만, 그 주소를 누구나 볼 수 있습니다.

## 구조

| 경로 | 내용 |
|---|---|
| `manifest.json` | 런처·서버가 읽는 최종 목록 (자동 생성, 직접 고치지 않음) |
| `pack/pack.json` | 팩 이름·버전, Minecraft/NeoForge 버전, Prism·Java 다운로드 정보, 서버 주소 |
| `pack/mods.json` | 모드 목록 (pack.py 가 관리) |
| `pack/files/` | 퀘스트·설정 파일 |
| `tools/pack.py` | 관리 도구 |
| `server/` | 서버용 `run-server.bat`, `server-sync.ps1` |
| `launcher/` | 런처 소스 (`build.bat`으로 빌드, Windows 기본 C# 컴파일러 사용) |

모드 파일 자체는 이 저장소에 올리지 않습니다. 각 모드는 Modrinth·CurseForge 원래 주소에서 받습니다.
