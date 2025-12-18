from dataclasses import dataclass
from database.select import select_list
# from werkzeug.security import check_password_hash


@dataclass
class ResultInfo:
    result: any = None
    status: bool = False
    err_message: str = ""


def model_route(provider, user_input: dict, sql_file='product.sql'):
    _sql = provider.get(sql_file)

    # === АВТОРИЗАЦИЯ ===
    if sql_file == 'auth.sql':
        params = [user_input.get('login', '')]

        try:
            raw_result = select_list(_sql, params)
            if not raw_result:
                return ResultInfo(status=False, err_message="Пользователь не найден")

            user_row = raw_result[0]  # (id, password, role)
            user_id, stored_password, role_name = user_row

            # ВРЕМЕННО: проверка пароля строкой (чтобы работало с текущей БД)
            if stored_password == user_input.get('password', ''):
                return ResultInfo(
                    result={'id': user_id, 'role': role_name},
                    status=True,
                    err_message=''
                )
            else:
                return ResultInfo(status=False, err_message="Неверный пароль")

            # ПОТОМ (когда перейдёшь на хэши) — заменишь на:
            # if check_password_hash(stored_password, user_input.get('password', '')):

        except Exception as e:
            return ResultInfo(status=False, err_message=f"Ошибка БД: {e}")

    # === ВСЕ ОСТАЛЬНЫЕ ЗАПРОСЫ (query, order, report) ===
    elif 'report' in sql_file:
        params = [user_input.get('month'), user_input.get('year')]
    else:
        query_type = user_input.get('query_type', 'department')
        if query_type == 'department':
            params = [user_input.get('department_id', '')]
        elif query_type == 'limit':
            min_l = user_input.get('min_limit', 0) or 0
            max_l = user_input.get('max_limit', 100000) or 100000
            params = [min_l, max_l]
        else:
            params = []

    try:
        result = select_list(_sql, params)
        return ResultInfo(result=result, status=bool(result), err_message='' if result else 'Пустой результат')
    except Exception as e:
        return ResultInfo(result=None, status=False, err_message=str(e))