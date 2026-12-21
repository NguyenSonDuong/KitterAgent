from pathlib import Path
from typing import List

from interfaces.i_config_service import IConfigService
from interfaces.i_prompt_service import IPromptService


class PromptService(IPromptService):
    """Quản lý việc đọc, lưu và liệt kê các file prompt hệ thống dạng .txt trong thư mục prompts."""

    def __init__(self, config_service: IConfigService) -> None:
        """
        Khởi tạo PromptService với IConfigService để xác định thư mục prompts.

        Args:
            config_service: Service cấu hình cung cấp đường dẫn thư mục prompts_dir.

        Returns:
            None.
        """
        self._config_service = config_service
        self._ensure_directory()

    def get_prompt(self, prompt_name: str) -> str:
        """
        Đọc nội dung của một file prompt theo tên (không cần đuôi .txt).

        Args:
            prompt_name: Tên định danh của file prompt cần đọc.

        Returns:
            Chuỗi nội dung văn bản đã loại bỏ khoảng trắng thừa ở hai đầu.
        """
        target_path = self._resolve_prompt_path(prompt_name)
        if not target_path.exists():
            raise FileNotFoundError(f"Prompt '{prompt_name}' not found at '{target_path}'.")
        return target_path.read_text(encoding="utf-8").strip()

    def list_prompts(self) -> List[str]:
        """
        Liệt kê tên tất cả các file prompt .txt hiện có trong thư mục prompts.

        Args:
            Không có.

        Returns:
            Danh sách tên các prompt đã sắp xếp theo thứ tự bảng chữ cái.
        """
        prompts_dir = self._ensure_directory()
        return sorted(file_path.stem for file_path in prompts_dir.glob("*.txt"))

    def save_prompt(self, prompt_name: str, content: str) -> None:
        """
        Lưu mới hoặc ghi đè nội dung của một file prompt .txt.

        Args:
            prompt_name: Tên định danh của file prompt.
            content: Nội dung văn bản cần lưu.

        Returns:
            None.
        """
        self._ensure_directory()
        target_path = self._resolve_prompt_path(prompt_name)
        target_path.write_text(content, encoding="utf-8")

    def _ensure_directory(self) -> Path:
        """
        Đảm bảo thư mục prompts tồn tại trên đĩa và trả về đối tượng Path.

        Args:
            Không có.

        Returns:
            Đường dẫn Path tới thư mục prompts.
        """
        prompts_dir = Path(self._config_service.get_config().prompts_dir)
        prompts_dir.mkdir(parents=True, exist_ok=True)
        return prompts_dir

    def _resolve_prompt_path(self, prompt_name: str) -> Path:
        """
        Kiểm tra tính hợp lệ của tên prompt và tạo đường dẫn file .txt an toàn.

        Args:
            prompt_name: Tên prompt đầu vào cần chuẩn hóa.

        Returns:
            Đường dẫn Path an toàn tới file .txt trong thư mục prompts.
        """
        clean_name = prompt_name.strip().removesuffix(".txt")
        if not clean_name or "/" in clean_name or "\\" in clean_name or ".." in clean_name:
            raise ValueError(f"Invalid prompt name: '{prompt_name}'.")
        return self._ensure_directory() / f"{clean_name}.txt"
