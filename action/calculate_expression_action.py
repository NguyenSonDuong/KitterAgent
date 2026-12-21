import ast
import operator
from typing import Any, Callable, Dict

from interfaces.i_action import IAction
from interfaces.i_socket_notifier import ISocketNotifier


class CalculateExpressionAction(IAction):
    """Action mẫu tính toán biểu thức số học cơ bản một cách an toàn bằng AST."""

    _BINARY_OPS: Dict[type, Callable[[float, float], float]] = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
    }
    _UNARY_OPS: Dict[type, Callable[[float], float]] = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    def __init__(self, socket_notifier: ISocketNotifier) -> None:
        """
        Khởi tạo action tính toán với ISocketNotifier được inject qua DI.

        Args:
            socket_notifier: Service dùng để phát log quá trình tính toán qua WebSocket.

        Returns:
            None.
        """
        self._socket_notifier = socket_notifier

    @property
    def name(self) -> str:
        """
        Trả về tên định danh duy nhất của tool tính toán biểu thức.

        Args:
            Không có.

        Returns:
            Chuỗi tên action.
        """
        return "calculate_expression"

    @property
    def description(self) -> str:
        """
        Trả về mô tả hướng dẫn AI cách sử dụng tool tính toán này.

        Args:
            Không có.

        Returns:
            Chuỗi mô tả chức năng của action.
        """
        return "Safely evaluates a basic arithmetic expression (e.g., '(12 + 8) * 3')."

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        """
        Trả về JSON Schema quy định tham số 'expression' bắt buộc phải có.

        Args:
            Không có.

        Returns:
            JSON Schema dictionary yêu cầu chuỗi 'expression'.
        """
        return {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "The arithmetic expression to evaluate.",
                }
            },
            "required": ["expression"],
        }

    async def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Phân tích, tính giá trị biểu thức số học và phát log kết quả qua Socket.

        Args:
            arguments: Dictionary chứa khóa 'expression' cần tính toán.

        Returns:
            Chuỗi kết quả số học hoặc thông báo lỗi nếu biểu thức không hợp lệ.
        """
        expression = str(arguments.get("expression", "")).strip()
        if not expression:
            return "Error: 'expression' argument is required."

        try:
            tree = ast.parse(expression, mode="eval")
            value = self._eval_node(tree.body)
            result_str = str(value)
        except Exception as exc:
            result_str = f"Error evaluating expression: {exc}"

        await self._socket_notifier.emit(
            event_type="action.log",
            message=f"Calculated '{expression}' -> {result_str}",
            source=self.name,
            data={"expression": expression, "result": result_str},
        )
        return result_str

    def _eval_node(self, node: ast.AST) -> float:
        """
        Đệ quy tính giá trị của một node biểu thức số học trong cây AST giới hạn.

        Args:
            node: Node AST cần tính toán.

        Returns:
            Giá trị số thực sau khi tính toán.
        """
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in self._BINARY_OPS:
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            return self._BINARY_OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in self._UNARY_OPS:
            operand = self._eval_node(node.operand)
            return self._UNARY_OPS[type(node.op)](operand)
        raise ValueError(f"Unsupported expression element: {type(node).__name__}")
