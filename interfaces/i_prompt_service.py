from abc import ABC, abstractmethod
from typing import List


class IPromptService(ABC):
    """Giao diện trừu tượng cho việc đọc, lưu và liệt kê các prompt hệ thống dạng file text."""

    @abstractmethod
    def get_prompt(self, prompt_name: str) -> str:
        """
        Đọc nội dung của một prompt hệ thống theo tên file (không cần đuôi .txt).

        Args:
            prompt_name: Tên định danh của prompt cần đọc.

        Returns:
            Chuỗi nội dung văn bản của prompt.
        """

    @abstractmethod
    def list_prompts(self) -> List[str]:
        """
        Liệt kê tên tất cả các file prompt hiện có trong thư mục prompts.

        Args:
            Không có.

        Returns:
            Danh sách tên các prompt (đã bỏ phần mở rộng .txt).
        """

    @abstractmethod
    def save_prompt(self, prompt_name: str, content: str) -> None:
        """
        Tạo mới hoặc ghi đè nội dung của một file prompt trong thư mục prompts.

        Args:
            prompt_name: Tên định danh của prompt cần lưu.
            content: Nội dung văn bản của prompt hệ thống.

        Returns:
            None.
        """
