#!/usr/bin/env python3
"""Python runner and input validator for ops-load-testing-k6-capacity."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "446",
  "slug": "ops-load-testing-k6-capacity",
  "title": "Kiểm thử chịu tải hệ thống bằng k6 và xác định ngưỡng nghẽn cổ chai",
  "description": "Thiết kế kịch bản kiểm thử hiệu năng và chịu tải (Load, Stress, Spike Testing) bằng Grafana k6 trên môi trường Staging tương đương Production, đo lường chính xác RPS, độ trễ p95/p99, tỷ lệ lỗi và xác định điểm nghẽn ở CPU, DB Pool hay Bandwidth.",
  "category": "Hạ tầng Cloud, VPS, DevOps & SecOps",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Mục tiêu hiệu năng (SLO)",
      "detail": "Số lượng người dùng đồng thời (VUs) hoặc RPS kỳ vọng, ngưỡng độ trễ p95 (ví dụ < 500ms) và tỷ lệ lỗi (< 1%)."
    },
    {
      "field": "Luồng nghiệp vụ trọng yếu",
      "detail": "Các kịch bản thật của người dùng (ví dụ: Trang chủ -> Xem chi tiết -> Đăng nhập -> Thêm giỏ -> Đặt hàng)."
    },
    {
      "field": "Môi trường Staging tương ứng",
      "detail": "URL Staging, dữ liệu giả lập đủ lớn tương đương Production và tài khoản test."
    },
    {
      "field": "Hệ thống giám sát đi kèm",
      "detail": "Grafana/Prometheus/htop để quan sát CPU, RAM, DB Connections trong lúc bắn tải."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Xác định các kịch bản người dùng thật và tỷ trọng lưu lượng",
      "actions": [
        "Phân tích log truy cập thực tế để chia tỷ trọng kịch bản (ví dụ 70% người dùng chỉ đọc/duyệt, 20% tìm kiếm/lọc, 10% đăng nhập và tạo đơn hàng).",
        "Chuẩn bị dữ liệu test đa dạng (nhiều user, nhiều ID sản phẩm) bằng SharedArray trong k6 để tránh kết quả bị sai lệch do 100% request trúng cache cùng một ID."
      ]
    },
    {
      "stepTitle": "Viết kịch bản k6 với Stages, Checks và Thresholds",
      "actions": [
        "Viết file script.js bằng k6: mô phỏng thời gian đọc của người dùng (sleep(1..3)), dùng check() xác minh status 200 và cấu trúc JSON trả về hợp lệ.",
        "Khai báo thresholds chặt chẽ (ví dụ http_req_failed: ['rate<0.01'], http_req_duration: ['p(95)<500']) để k6 tự động đánh giá Pass/Fail."
      ]
    },
    {
      "stepTitle": "Chạy tuần tự Smoke Test -> Load Test -> Stress Test",
      "actions": [
        "Bắt đầu bằng Smoke Test (1-5 VUs trong 1 phút) để chắc chắn script không có lỗi logic.",
        "Tăng dần sang Average-Load Test (tải mục tiêu) và Stress Test (tăng bậc thang đến khi p95 tăng vọt hoặc xuất hiện lỗi 5xx) để tìm giới hạn tối đa của hệ thống."
      ]
    },
    {
      "stepTitle": "Đối chiếu biểu đồ k6 với tài nguyên hệ thống để tìm cổ chai",
      "actions": [
        "Nếu CPU app 100% -> nghẽn ở xử lý code/worker (cần thêm worker/scale ngang hoặc tối ưu code); nếu CPU app thấp nhưng độ trễ cao -> kiểm tra DB Connection Pool hoặc truy vấn chậm.",
        "Kiểm tra giới hạn file descriptor (ulimit -n), Nginx worker_connections và băng thông mạng xem có bị chạm trần hay không."
      ]
    },
    {
      "stepTitle": "Lập báo cáo năng lực chịu tải và đề xuất tối ưu",
      "actions": [
        "Ghi nhận rõ ngưỡng RPS tối đa an toàn, p95/p99 tại ngưỡng đó và điểm nghẽn đầu tiên xuất hiện.",
        "Đề xuất các hành động khắc phục (thêm index, bật cache Redis, tăng DB pool, nâng cấp CPU) và chạy lại k6 để kiểm chứng mức cải thiện."
      ]
    }
  ],
  "rules": [
    "Quy tắc Mô phỏng thực tế: Luôn dùng sleep() (think time) và dữ liệu đầu vào ngẫu nhiên trong k6; bắn dồn dập không nghỉ vào 1 URL tĩnh chỉ đo được tốc độ cache chứ không đo được tải ứng dụng thật.",
    "Luôn đặt ngưỡng Pass/Fail bằng p95 hoặc p99, không bao giờ chỉ nhìn vào Average Latency.",
    "Chú ý tắt/điều chỉnh Rate Limit trên môi trường Staging khi chạy k6 từ một IP duy nhất, hoặc chạy kiểm thử từ IP được whitelist."
  ],
  "pitfalls": [
    "Chạy k6 bắn trực tiếp vào môi trường Production vào giờ hành chính làm sập dịch vụ thật hoặc tạo hàng nghìn đơn hàng rác vào database.",
    "Quên kiểm tra nội dung response trong k6: server trả về HTTP 200 kèm trang lỗi hoặc JSON rỗng nhưng k6 vẫn báo 0% lỗi nếu không viết check().",
    "Chạy k6 trên chính VPS đang bị kiểm thử khiến tiến trình k6 tranh giành CPU/RAM với ứng dụng."
  ],
  "checklist": [
    "Bộ kịch bản kiểm thử k6 (Smoke, Load, Stress) có checks và thresholds rõ ràng.",
    "Báo cáo kết quả đo (RPS, VUs tối đa, p95/p99 latency, tỷ lệ lỗi).",
    "Phân tích xác định nút thắt cổ chai (CPU, RAM, DB Pool, Slow Query, Network).",
    "Danh sách khuyến nghị tối ưu hoặc nâng cấp hạ tầng kèm kết quả đo lại sau tối ưu."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
