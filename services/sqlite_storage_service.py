import json
import sqlite3
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

from interfaces.i_config_service import IConfigService
from interfaces.i_data_storage_service import IDataStorageService
from models.agent_run_record import AgentRunRecord
from utils.time_helper import utc_now_iso


class SqliteStorageService(IDataStorageService):
    """Service lưu trữ dữ liệu bền vững bằng SQLite cho dữ liệu tổng quát và lịch sử Agent."""

    def __init__(self, config_service: IConfigService) -> None:
        """
        Khởi tạo SqliteStorageService và tạo sẵn các bảng dữ liệu nếu chưa tồn tại.

        Args:
            config_service: Service cấu hình cung cấp đường dẫn database_path.

        Returns:
            None.
        """
        self._config_service = config_service
        self._lock = threading.Lock()
        self._db_path = Path(self._config_service.get_config().database_path)
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_schema()

    def save_item(self, collection: str, key: str, data: Dict[str, Any]) -> None:
        """
        Lưu hoặc cập nhật một bản ghi JSON theo collection và key vào bảng kv_store.

        Args:
            collection: Tên nhóm dữ liệu.
            key: Khóa định danh duy nhất của bản ghi trong collection.
            data: Dữ liệu dictionary cần lưu trữ dưới dạng JSON.

        Returns:
            None.
        """
        serialized = json.dumps(data, ensure_ascii=False)
        now = utc_now_iso()
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO kv_store (collection, item_key, value_json, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(collection, item_key) DO UPDATE SET
                    value_json = excluded.value_json,
                    updated_at = excluded.updated_at
                """,
                (collection, key, serialized, now),
            )
            conn.commit()

    def get_item(self, collection: str, key: str) -> Optional[Dict[str, Any]]:
        """
        Truy xuất một bản ghi JSON từ bảng kv_store theo collection và key.

        Args:
            collection: Tên nhóm dữ liệu.
            key: Khóa định danh cần tìm.

        Returns:
            Dictionary dữ liệu đã giải mã hoặc None nếu không tồn tại.
        """
        with self._lock, self._connect() as conn:
            row = conn.execute(
                "SELECT value_json FROM kv_store WHERE collection = ? AND item_key = ?",
                (collection, key),
            ).fetchone()
        if row is None:
            return None
        return json.loads(row[0])

    def list_items(self, collection: str) -> Dict[str, Dict[str, Any]]:
        """
        Liệt kê toàn bộ các bản ghi JSON thuộc một collection trong bảng kv_store.

        Args:
            collection: Tên nhóm dữ liệu cần lấy danh sách.

        Returns:
            Dictionary ánh xạ từ item_key sang dữ liệu JSON tương ứng.
        """
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT item_key, value_json FROM kv_store WHERE collection = ? ORDER BY updated_at DESC",
                (collection,),
            ).fetchall()
        return {row[0]: json.loads(row[1]) for row in rows}

    def delete_item(self, collection: str, key: str) -> bool:
        """
        Xóa một bản ghi khỏi bảng kv_store theo collection và key.

        Args:
            collection: Tên nhóm dữ liệu.
            key: Khóa định danh cần xóa.

        Returns:
            True nếu có bản ghi bị xóa, False nếu không tìm thấy.
        """
        with self._lock, self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM kv_store WHERE collection = ? AND item_key = ?",
                (collection, key),
            )
            conn.commit()
            return cursor.rowcount > 0

    def save_agent_run(self, record: AgentRunRecord) -> None:
        """
        Lưu một bản ghi lịch sử chạy Agent vào bảng agent_runs.

        Args:
            record: Đối tượng AgentRunRecord chứa toàn bộ thông tin lượt chạy.

        Returns:
            None.
        """
        actions_json = json.dumps(record.executed_actions, ensure_ascii=False)
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO agent_runs (
                    task_id, provider_name, prompt, success, output,
                    iterations, executed_actions_json, error, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.task_id,
                    record.provider_name,
                    record.prompt,
                    int(record.success),
                    record.output,
                    record.iterations,
                    actions_json,
                    record.error,
                    record.created_at,
                ),
            )
            conn.commit()

    def list_agent_runs(self, limit: int = 20) -> List[AgentRunRecord]:
        """
        Lấy danh sách các lượt chạy Agent gần nhất từ bảng agent_runs.

        Args:
            limit: Số lượng bản ghi tối đa cần trả về.

        Returns:
            Danh sách các đối tượng AgentRunRecord sắp xếp từ mới đến cũ.
        """
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                """
                SELECT task_id, provider_name, prompt, success, output,
                       iterations, executed_actions_json, error, created_at
                FROM agent_runs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [
            AgentRunRecord(
                task_id=row[0],
                provider_name=row[1],
                prompt=row[2],
                success=bool(row[3]),
                output=row[4],
                iterations=row[5],
                executed_actions=json.loads(row[6]),
                error=row[7],
                created_at=row[8],
            )
            for row in rows
        ]

    def _connect(self) -> sqlite3.Connection:
        """
        Mở một kết nối mới tới file cơ sở dữ liệu SQLite.

        Args:
            Không có.

        Returns:
            Thực thể sqlite3.Connection.
        """
        return sqlite3.connect(self._db_path)

    def _initialize_schema(self) -> None:
        """
        Khởi tạo cấu trúc các bảng kv_store và agent_runs nếu chưa tồn tại.

        Args:
            Không có.

        Returns:
            None.
        """
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS kv_store (
                    collection TEXT NOT NULL,
                    item_key TEXT NOT NULL,
                    value_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (collection, item_key)
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS agent_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL,
                    provider_name TEXT NOT NULL,
                    prompt TEXT NOT NULL,
                    success INTEGER NOT NULL,
                    output TEXT NOT NULL,
                    iterations INTEGER NOT NULL,
                    executed_actions_json TEXT NOT NULL,
                    error TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()
