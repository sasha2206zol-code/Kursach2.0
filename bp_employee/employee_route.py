import os
from flask import Blueprint, render_template, request, redirect, url_for, flash

from auth.access import login_required, group_required
from database.sql_provider import SQLProvider
from database.DB_context_manager import DBContextManager
from flask import current_app

bp_employee = Blueprint('bp_employee', __name__, template_folder='templates')
provider = SQLProvider(os.path.join(os.path.dirname(__file__), 'sql'))

@bp_employee.route('/', methods=['GET'])
@login_required
@group_required
def employee_list():
    with DBContextManager(current_app.config['db_config']) as cursor:
        if cursor is None:
            flash('Ошибка соединения с БД', 'error')
            return render_template('employee_list.html', employees=[])

        _sql = provider.get('select_employees.sql')
        cursor.execute(_sql)
        employees = cursor.fetchall()

        # Преобразование в список словарей для шаблона
        columns = ['employee_id', 'last_name', 'address', 'birth_date', 'position', 'hire_date', 'department_id']
        employees = [dict(zip(columns, row)) for row in employees]

    return render_template('employee_list.html', employees=employees)

@bp_employee.route('/add', methods=['GET', 'POST'])
@login_required
@group_required
def employee_add():
    if request.method == 'GET':
        return render_template('employee_add.html')

    elif request.method == 'POST':
        action = request.form.get('action')
        if action == 'cancel':
            flash('Добавление отменено', 'info')
            return redirect(url_for('bp_employee.employee_list'))

        # Добавляем нового сотрудника
        last_name = request.form.get('last_name')
        address = request.form.get('address')
        birth_date = request.form.get('birth_date')
        position = request.form.get('position')
        hire_date = request.form.get('hire_date')
        department_id = request.form.get('department_id')

        if not all([last_name, position, hire_date, department_id]):
            flash('Заполните обязательные поля', 'error')
            return render_template('employee_add.html')

        with DBContextManager(current_app.config['db_config']) as cursor:
            if cursor is None:
                flash('Ошибка соединения с БД', 'error')
                return redirect(url_for('bp_employee.employee_list'))

            _sql = provider.get('insert_employee.sql')
            params = [last_name, address, birth_date, position, hire_date, department_id]
            cursor.execute(_sql, params)

        flash('Сотрудник добавлен', 'success')
        return redirect(url_for('bp_employee.employee_list'))

@bp_employee.route('/edit/<int:employee_id>', methods=['GET', 'POST'])
@login_required
@group_required
def employee_edit(employee_id):
    if request.method == 'GET':
        with DBContextManager(current_app.config['db_config']) as cursor:
            if cursor is None:
                flash('Ошибка соединения с БД', 'error')
                return redirect(url_for('bp_employee.employee_list'))

            _sql = provider.get('select_employee_by_id.sql')
            cursor.execute(_sql, [employee_id])
            employee = cursor.fetchone()

            if not employee:
                flash('Сотрудник не найден', 'error')
                return redirect(url_for('bp_employee.employee_list'))

            columns = ['employee_id', 'last_name', 'address', 'birth_date', 'position', 'hire_date', 'department_id']
            employee = dict(zip(columns, employee))

        return render_template('employee_edit.html', employee=employee)

    elif request.method == 'POST':
        action = request.form.get('action')
        if action == 'cancel':
            flash('Изменения не сохранены', 'info')
            return redirect(url_for('bp_employee.employee_list'))

        # Сохраняем изменения
        last_name = request.form.get('last_name')
        address = request.form.get('address')
        birth_date = request.form.get('birth_date')
        position = request.form.get('position')
        hire_date = request.form.get('hire_date')
        department_id = request.form.get('department_id')

        with DBContextManager(current_app.config['db_config']) as cursor:
            if cursor is None:
                flash('Ошибка соединения с БД', 'error')
                return redirect(url_for('bp_employee.employee_list'))

            _sql = provider.get('update_employee.sql')
            params = [last_name, address, birth_date, position, hire_date, department_id, employee_id]
            cursor.execute(_sql, params)

        flash('Изменения сохранены', 'success')
        return redirect(url_for('bp_employee.employee_list'))

@bp_employee.route('/delete/<int:employee_id>', methods=['POST'])
@login_required
@group_required
def employee_delete(employee_id):
    with DBContextManager(current_app.config['db_config']) as cursor:
        if cursor is None:
            flash('Ошибка соединения с БД', 'error')
            return redirect(url_for('bp_employee.employee_list'))

        _sql = provider.get('delete_employee.sql')  # DELETE FROM employees WHERE employee_id = %s;
        cursor.execute(_sql, [employee_id])

    flash('Сотрудник удален', 'success')
    return redirect(url_for('bp_employee.employee_list'))