"""Иерархия собственных исключений симулятора Машины Тьюринга."""


class TuringError(Exception):
    """Базовое исключение симулятора Машины Тьюринга."""


class ValidationError(TuringError):
    """Ошибка валидации программы, алфавита или входной ленты."""


class InvalidSymbolError(ValidationError):
    """Символ не соответствует требованиям (должен быть длиной ровно 1 символ)."""


class InvalidDirectionError(ValidationError):
    """Некорректное направление сдвига головки (допустимы только L, R, N)."""


class InvalidStateError(ValidationError):
    """Некорректное или пустое имя состояния Машины Тьюринга."""


class DuplicateRuleError(ValidationError):
    """Конфликт детерминизма: правило для пары (состояние, символ) уже задано."""


class MissingTransitionError(TuringError):
    """Отсутствует правило перехода δ(q, s) для текущей конфигурации."""


class StepLimitExceededError(TuringError):
    """Превышен лимит шагов выполнения (защита от зацикливания)."""


class ProgramFormatError(ValidationError):
    """Ошибка формата файла программы (.json)."""


class DatabaseError(TuringError):
    """Ошибка подключения или выполнения запроса к базе данных."""


class BookmarkNotFoundError(TuringError):
    """Сохранённая метка с указанным идентификатором не найдена в базе данных."""


class DuplicateBookmarkError(TuringError):
    """Метка с таким названием уже сохранена в базе данных."""
