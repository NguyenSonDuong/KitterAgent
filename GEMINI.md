\# Project Rules \& Coding Standards (Python AI Agent Core)



\## 1. Architecture \& File Organization

\- \*\*Strict Clean Architecture / Layered Design:\*\* Tách biệt rõ ràng các tầng: `core` (DI container, config, exceptions), `models` (schemas/DTOs), `interfaces` (abstract base classes), `services` (business logic, AI providers, WebSocket), `agents` (orchestrator, actions/tools), `api` (REST \& Socket endpoints), và `utils` (reusable helper functions).

\- \*\*One Class Per File:\*\* Mỗi file Python \*\*chỉ được phép chứa tối đa 1 class\*\* (bao gồm cả class Interface, Model/DTO, Service, Action). Tên file đặt theo `snake\_case` trùng với tên class (ví dụ: `openai\_provider.py` chứa `OpenAIProvider`).

\- \*\*Keep Files Small \& Focused:\*\* Không viết file quá dài hoặc ôm đồm nhiều trách nhiệm. Các hàm tiện ích dùng chung, tái sử dụng phải được tách thành module riêng trong `utils/`.



\## 2. Dependency Injection (DI)

\- \*\*DI-First Design:\*\* Mọi service (AI providers, Config manager, Socket broadcaster, Agent runner) đều phải được thiết kế theo hướng lập trình hướng giao diện (dùng `abc.ABC` / `Protocol`) và đăng ký vào DI Container trung tâm (tương tự `IServiceCollection` trong .NET).

\- \*\*Constructor Injection:\*\* Các class phụ thuộc nhau phải nhận dependency qua `\_\_init\_\_`, tuyệt đối không tự khởi tạo (`new`) service con trực tiếp bên trong class.

\- \*\*Global Socket Broadcaster via DI:\*\* Cơ chế gửi message qua WebSocket/Socket phải được đóng gói thành 1 service độc lập (ví dụ `ISocketNotifier`) và inject được vào bất kỳ layer/service/action nào để đẩy tiến trình (process logs/events) theo thời gian thực.



\## 3. Commenting \& Documentation Style

\- \*\*NO Inline Clutter:\*\* Tuyệt đối \*\*không comment lung tung\*\* giải thích từng dòng code bên trong thân hàm.

\- \*\*Function Docstrings Only:\*\* Chỉ viết comment (docstring) ngay đầu mỗi hàm/method để nêu rõ:

&#x20; 1. Ý nghĩa / tác dụng của hàm.

&#x20; 2. Ý nghĩa các đối số truyền vào (`Args`).

&#x20; 3. Ý nghĩa giá trị trả ra (`Returns`).



\## 4. Coding \& Configuration Standards

\- Sử dụng Type Hints đầy đủ cho mọi hàm và thuộc tính.

\- Toàn bộ cấu hình hệ thống (AI providers, API keys, Base URL, Model name, Socket port...) phải được lưu trữ và đọc/ghi qua định dạng JSON.

\- Đảm bảo hỗ trợ linh hoạt chuẩn OpenAI-compatible API để tương thích cả Local AI (như LM Studio), OpenAI online, Gemini, và Anthropic.



