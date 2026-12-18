#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="446"
SKILL_SLUG="ops-load-testing-k6-capacity"
REPO_URL="https://github.com/vbc-official/ops-load-testing-k6-capacity.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Mục tiêu hiệu năng (SLO)" "Số lượng người dùng đồng thời (VUs) hoặc RPS kỳ vọng, ngưỡng độ trễ p95 (ví dụ < 500ms) và tỷ lệ lỗi (< 1%)."
  printf '  - %s: %s\n' "Luồng nghiệp vụ trọng yếu" "Các kịch bản thật của người dùng (ví dụ: Trang chủ -> Xem chi tiết -> Đăng nhập -> Thêm giỏ -> Đặt hàng)."
  printf '  - %s: %s\n' "Môi trường Staging tương ứng" "URL Staging, dữ liệu giả lập đủ lớn tương đương Production và tài khoản test."
  printf '  - %s: %s\n' "Hệ thống giám sát đi kèm" "Grafana/Prometheus/htop để quan sát CPU, RAM, DB Connections trong lúc bắn tải."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Bộ kịch bản kiểm thử k6 (Smoke, Load, Stress) có checks và thresholds rõ ràng."
  printf '%s\n' "2. [ ] Báo cáo kết quả đo (RPS, VUs tối đa, p95/p99 latency, tỷ lệ lỗi)."
  printf '%s\n' "3. [ ] Phân tích xác định nút thắt cổ chai (CPU, RAM, DB Pool, Slow Query, Network)."
  printf '%s\n' "4. [ ] Danh sách khuyến nghị tối ưu hoặc nâng cấp hạ tầng kèm kết quả đo lại sau tối ưu."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
