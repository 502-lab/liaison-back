#!/usr/bin/env bash
# ERD 그림을 각자 PC에서 만든다(README 3장). 결과물은 docs/erd/build/에 두고 커밋하지 않는다.
#   docs/erd/draw.sh design   DBML 설계 그림. 임시 PostgreSQL에 넣어 보므로 설계 SQL이 실제로 들어가는지도 확인된다
#   docs/erd/draw.sh actual   Flyway를 적용한 로컬 DB(docker compose의 db)의 실제 그림
#   docs/erd/draw.sh design consent   영역 하나(그 영역 표 + 그 표가 가리키는 다른 표)만. 영역은 docs/erd의 파일 이름
#   docs/erd/draw.sh design v1.0      버전 하나(v1.0 표 + 그 표가 가리키는 다른 표)만. v1이면 v1.x 전부. 표 note의 ' · vX.Y'로 고름
#   docs/erd/draw.sh design --ko      그림 위 이름에 한글 이름·버전을 붙임(note 첫 마디에서 뽑음, README 4장 규칙)
#   영역·버전·--ko는 함께 쓸 수 있다. 예: docs/erd/draw.sh design consent v1.0 --ko
#   docs/erd/draw.sh site     개발 서버 /docs/에 올리는 화면: 목차 + 전체·영역 묶음·버전 구간 보기(views.json), 한글·코드 이름 두 벌
# 필요한 것: Docker, Node.js(npx), python3
#
# Liam의 SQL 읽기는 큰 파일에서 표·칸 설명과 인덱스를 빠뜨린다. 그래서 DB 카탈로그를 tbls로 JSON으로 뽑아 Liam에 준다.
set -euo pipefail

DBML_CLI="@dbml/cli@12.0.0"
LIAM_CLI="@liam-hq/cli@0.7.24"
TBLS_IMAGE="ghcr.io/k1low/tbls:v1.96.1@sha256:0d90f07aed0c423a6012d542358c10b13fcdf15a1074ceee3d73676c87cc2f79"
PG_IMAGE="postgres:17-alpine"

mode="${1:-}"
if [[ "$mode" != "design" && "$mode" != "actual" && "$mode" != "site" ]]; then
  echo "사용법: docs/erd/draw.sh design|actual [영역] [vX.Y] [--ko]   영역은 docs/erd의 파일 이름(예: consent)" >&2
  echo "        docs/erd/draw.sh site" >&2
  exit 2
fi
shift
if [[ "$mode" == "site" && $# -gt 0 ]]; then
  echo "site에는 영역·버전·--ko를 붙이지 않습니다(묶음과 버전 구간은 docs/erd/views.json)." >&2
  exit 2
fi
area="" ver="" ko=""
for arg in "$@"; do
  case "$arg" in
    --ko) ko=1 ;;
    v[0-9]*) ver="${arg#v}" ;;
    *) area="$arg" ;;
  esac
done

root="$(git rev-parse --show-toplevel)"
cd "$root"
if [[ -n "$area" && ( "$area" == "project" || ! -f "docs/erd/$area.dbml" ) ]]; then
  echo "영역 파일이 없습니다: docs/erd/$area.dbml" >&2
  exit 2
fi
if [[ -n "$ver" && ! "$ver" =~ ^[0-9]+(\.[0-9]+)?$ ]]; then
  echo "버전은 v1.0이나 v1처럼 적습니다: v$ver" >&2
  exit 2
fi
build="docs/erd/build"
mkdir -p "$build"
# site는 설계 그림의 카탈로그를 쓴다. 무거운 단계 전에 묶음 검사부터 한다.
catalog="$mode"
if [[ "$mode" == "site" ]]; then
  catalog="design"
  python3 -I docs/erd/erd_views.py check docs/erd/views.json docs/erd
fi

# $1: DB가 도는 컨테이너, $2: 그 컨테이너 안에서 본 DB 주소
tbls_json() {
  docker run --rm --network "container:$1" --user "$(id -u):$(id -g)" \
    -v "$root/$build:/out" "$TBLS_IMAGE" \
    out -t json -o "/out/$catalog.tbls.json" "$2"
}

if [[ "$catalog" == "design" ]]; then
  cat docs/erd/*.dbml > "$build/design.dbml"
  npx -y -p "$DBML_CLI" dbml2sql --postgres -o "$build/design.sql" "$build/design.dbml"

  name="liaison-erd-design-$$"
  # 그림만 그리고 지우는 임시 DB다. 포트를 열지 않고 비밀번호도 두지 않는다.
  docker run -d --rm --name "$name" -e POSTGRES_HOST_AUTH_METHOD=trust -e POSTGRES_DB=erd "$PG_IMAGE" > /dev/null
  trap 'docker rm -f "$name" > /dev/null 2>&1 || true' EXIT
  # 초기화 중의 임시 서버는 TCP를 열지 않으므로, 127.0.0.1로 응답하면 진짜 서버가 뜬 것이다.
  for _ in $(seq 1 60); do
    docker exec "$name" pg_isready -q -h 127.0.0.1 -U postgres -d erd && break
    sleep 1
  done
  docker exec -i "$name" psql -q -v ON_ERROR_STOP=1 -h 127.0.0.1 -U postgres -d erd < "$build/design.sql"
  tbls_json "$name" "postgres://postgres@localhost:5432/erd?sslmode=disable"
else
  cid="$(docker compose ps -q db)"
  if [[ -z "$cid" ]]; then
    echo "먼저 docker compose up --build -d 로 앱과 DB를 띄우세요(앱이 뜨면서 Flyway를 적용합니다)." >&2
    exit 1
  fi
  # printenv가 붙인 마지막 줄바꿈 하나만 떼고, 값의 공백·특수 문자는 그대로 둔 채 주소용으로 인코딩한다.
  env_enc() {
    docker exec "$cid" printenv "$1" | python3 -I -c 'import sys, urllib.parse
v = sys.stdin.read()
print(urllib.parse.quote(v[:-1] if v.endswith("\n") else v, safe=""))'
  }
  user="$(env_enc POSTGRES_USER)"
  db="$(env_enc POSTGRES_DB)"
  pw="$(env_enc POSTGRES_PASSWORD)"
  tbls_json "$cid" "postgres://$user:$pw@localhost:5432/$db?sslmode=disable"
fi

if [[ "$mode" == "site" ]]; then
  views="$build/site-json"
  site="$build/site"
  rm -rf "${views:?}" "${site:?}"
  mkdir -p "$views" "$site/en"
  python3 -I docs/erd/erd_views.py site "$build/design.tbls.json" docs/erd/views.json docs/erd "$views"
  # 보기마다 Liam 그림을 만든다. 자산(assets)은 모든 보기가 같아서 한 벌만 두고 나머지는 링크로 가리킨다.
  while read -r slug; do
    for lang in ko en; do
      if [[ "$lang" == "ko" ]]; then dir="$site/$slug" up=".."; else dir="$site/en/$slug" up="../.."; fi
      npx -y "$LIAM_CLI" erd build --format tbls --input "$views/$slug.$lang.json" --output-dir "$dir" > /dev/null
      if [[ -d "$site/_assets" ]]; then
        rm -rf "$dir/assets"
      else
        mv "$dir/assets" "$site/_assets"
      fi
      ln -s "$up/_assets" "$dir/assets"
    done
  done < "$views/slugs.txt"
  python3 -I docs/erd/erd_views.py index docs/erd/views.json "$views" "$site" \
    "$(git rev-parse --short HEAD)" "$(date -u '+%Y-%m-%d %H:%M')"
  echo "보기: python3 -m http.server --bind 127.0.0.1 --directory $site 8000 그리고 브라우저에서 http://localhost:8000/"
  exit 0
fi

# 표 이름 앞의 public.을 떼고, 고른 영역·버전의 표와 그 표가 가리키는 표만 남기고, --ko면 한글 이름을 붙인다(erd_views.py).
out="$mode${area:+-$area}${ver:+-v$ver}${ko:+-ko}"
python3 -I docs/erd/erd_views.py one "$build/$mode.tbls.json" "$build/$out.json" "${area:+docs/erd/$area.dbml}" "$ver" "$ko"

rm -rf "${build:?}/$out"
npx -y "$LIAM_CLI" erd build --format tbls --input "$build/$out.json" --output-dir "$build/$out"
echo "보기: python3 -m http.server --bind 127.0.0.1 --directory $build/$out 8000 그리고 브라우저에서 http://localhost:8000/?showMode=KEY_ONLY (키 칸만)"
