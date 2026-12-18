import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
