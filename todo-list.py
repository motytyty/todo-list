from flask import Flask, request, redirect, url_for

app = Flask(__name__)

# База данных: { username: { password, email, tasks: [] } }
data = {}

STYLE = '''
<style>
    * { box-sizing: border-box; }
    body {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        min-height: 100vh;
        display: flex;
        justify-content: center;
        align-items: center;
        margin: 0;
        padding: 20px;
    }

    .auth-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(15px);
        padding: 40px;
        border-radius: 30px;
        box-shadow: 0 15px 45px rgba(0, 0, 0, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.2);
        color: white;
        text-align: center;
        width: 100%;
        max-width: 400px;
    }

    .container-wide {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(15px);
        padding: 30px;
        border-radius: 25px;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.2);
        color: white;
        width: 100%;
        max-width: 1100px;
        height: 85vh;
        display: flex;
        flex-direction: column;
    }

    .profile-grid {
        display: grid;
        grid-template-columns: 350px 1fr;
        gap: 30px;
        flex-grow: 1;
        overflow: hidden;
    }

    input, select, textarea {
        width: 100%;
        padding: 12px;
        margin-bottom: 15px;
        border-radius: 10px;
        border: 1px solid rgba(0,0,0,0.1);
        background: white;
        font-size: 1rem;
    }

    .btn-add {
        background: #6c5ce7; color: white;
        padding: 12px 20px; border-radius: 10px; border: none;
        font-weight: bold; cursor: pointer; text-decoration: none;
        display: inline-block; text-align: center; font-size: 1rem;
    }
    .btn-add:hover { background: #5f27cd; }

    .task-list { overflow-y: auto; padding-right: 10px; list-style: none; margin: 0; }
    .task-item {
        background: rgba(255, 255, 255, 0.15);
        margin-bottom: 15px; padding: 20px; border-radius: 15px;
        border-left: 5px solid #6c5ce7;
    }
    .pinned { border-left-color: #f1c40f; background: rgba(241, 196, 15, 0.1); }

    .category-badge {
        background: #fdcb6e; color: #2d3436;
        padding: 3px 10px; border-radius: 6px; font-size: 0.75rem; font-weight: bold;
    }

    #modal-overlay {
        display: none;
        position: fixed; top: 0; left: 0; width: 100%; height: 100%;
        background: rgba(0,0,0,0.7); backdrop-filter: blur(8px);
        z-index: 1000; justify-content: center; align-items: center;
    }
    .modal-box {
        background: white; color: #2d3436; padding: 30px;
        border-radius: 25px; width: 90%; max-width: 500px;
        box-shadow: 0 20px 50px rgba(0,0,0,0.5);
    }
    .modal-btns { display: flex; gap: 10px; margin-top: 20px; }
</style>
'''


@app.route('/')
def index():
    return f'''{STYLE}
    <div class="auth-card">
        <h1>Ваш Блокнот</h1>
        <p style="opacity:0.8;">Планируй свой день эффективно</p>
        <a href="/login" class="btn-add" style="width:100%; margin-bottom:15px;">Войти</a>
        <br>
        <a href="/register" style="color:white; text-decoration:none; opacity:0.7; font-size:0.9rem;">Создать аккаунт</a>
    </div>'''


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user, email, pw = request.form.get('username'), request.form.get('email'), request.form.get('password')
        if user in data: return f"{STYLE}<div class='auth-card'><h3>Логин занят</h3><a href='/register' class='btn-add'>Назад</a></div>"
        data[user] = {'password': pw, 'email': email, 'tasks': []}
        return redirect(url_for('login'))
    return f'''{STYLE}
    <div class="auth-card">
        <h2>Регистрация</h2>
        <form method="post">
            <input type="text" name="username" placeholder="Придумайте логин" required>
            <input type="email" name="email" placeholder="Электронная почта" required>
            <input type="password" name="password" placeholder="Пароль" required>
            <button type="submit" class="btn-add" style="width:100%;">Зарегистрироваться</button>
        </form>
        <a href="/" style="color:white; font-size: 0.8rem; display:block; margin-top:15px; opacity:0.7;">← На главную</a>
    </div>'''


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user, pw = request.form.get('username'), request.form.get('password')
        if data.get(user) and data[user]['password'] == pw: return redirect(url_for('profile', username=user))
        return f"{STYLE}<div class='auth-card'><h3>Ошибка входа</h3><a href='/login' class='btn-add'>Назад</a></div>"
    return f'''{STYLE}
    <div class="auth-card">
        <h2>Вход</h2>
        <form method="post">
            <input type="text" name="username" placeholder="Логин" required>
            <input type="password" name="password" placeholder="Пароль" required>
            <button type="submit" class="btn-add" style="width:100%;">Войти</button>
        </form>
        <a href="/forgot" style="color:white; font-size: 0.85rem; display:block; margin-top:10px; text-decoration:none; opacity:0.9;">Забыли пароль?</a>
        <hr style="margin: 20px 0; opacity:0.2;">
        <a href="/register" style="color:white; font-size: 0.8rem; opacity:0.7; text-decoration:none;">Нет аккаунта? Создать</a>
    </div>'''


@app.route('/forgot', methods=['GET', 'POST'])
def forgot():
    result_html = ""
    if request.method == 'POST':
        email = request.form.get('email')
        found = False
        for user in data:
            if data[user]['email'] == email:
                result_html = f"<div style='background:rgba(85, 239, 196, 0.2); padding:15px; border-radius:10px; margin-bottom:15px;'>Ваш пароль: <b>{data[user]['password']}</b></div>"
                found = True
                break
        if not found:
            result_html = "<div style='background:rgba(255, 118, 117, 0.2); padding:15px; border-radius:10px; margin-bottom:15px;'>Email не найден</div>"

    return f'''{STYLE}
    <div class="auth-card">
        <h2>Восстановление</h2>
        <p style="font-size: 0.9rem; opacity:0.8; margin-bottom:20px;">Введите почту, указанную при регистрации</p>
        {result_html}
        <form method="post">
            <input type="email" name="email" placeholder="email@example.com" required>
            <button type="submit" class="btn-add" style="width:100%;">Найти пароль</button>
        </form>
        <a href="/login" style="color:white; font-size: 0.8rem; display:block; margin-top:15px; opacity:0.7;">Назад ко входу</a>
    </div>'''


@app.route('/profile/<username>')
def profile(username):
    if username not in data: return redirect(url_for('index'))
    tasks = data[username]['tasks']
    sorted_tasks = sorted(enumerate(tasks), key=lambda x: x[1]['pinned'], reverse=True)

    tasks_html = ""
    for idx, t in sorted_tasks:
        tasks_html += f'''
        <div class="task-item {"pinned" if t['pinned'] else ""}">
            <div style="display:flex; justify-content:space-between; align-items:start;">
                <div>
                    <span class="category-badge">{t['category']}</span>
                    <h3 style="margin:5px 0;">{t['title']}</h3>
                </div>
                <a href="/pin/{username}/{idx}" style="text-decoration:none; font-size:1.2rem;">{"📌" if t['pinned'] else "📍"}</a>
            </div>
            <p style="opacity:0.9; margin:10px 0;">{t['text']}</p>
            <div style="text-align:right; gap:15px; display:flex; justify-content:flex-end;">
                <button onclick="openEditModal('{username}', {idx}, '{t['title']}', '{t['category']}', '{t['text']}')" style="background:none; border:none; color:#fdcb6e; cursor:pointer; font-weight:bold; padding:0;">ИЗМЕНИТЬ</button>
                <button onclick="confirmDeleteTask('{username}', {idx})" style="background:none; border:none; color:#ff7675; cursor:pointer; font-weight:bold; padding:0;">УДАЛИТЬ</button>
            </div>
        </div>'''

    return f'''{STYLE}
    <div id="modal-overlay">
        <div class="modal-box" id="modal-content"></div>
    </div>

    <script>
        const overlay = document.getElementById('modal-overlay');
        const content = document.getElementById('modal-content');

        function closeModal() {{ overlay.style.display = 'none'; }}

        function confirmExit() {{
            content.innerHTML = `
                <h2>Выход</h2>
                <p>Вы точно хотите выйти из аккаунта?</p>
                <div class="modal-btns">
                    <button class="btn-add" style="background:#b2bec3; flex:1;" onclick="closeModal()">Отмена</button>
                    <a href="/" class="btn-add" style="flex:1;">Выйти</a>
                </div>`;
            overlay.style.display = 'flex';
        }}

        function confirmDeleteAcc(user) {{
            content.innerHTML = `
                <h2 style="color:#d63031;">Удаление аккаунта</h2>
                <p>Вы уверены? Все данные будут удалены навсегда.</p>
                <div class="modal-btns">
                    <button class="btn-add" style="background:#b2bec3; flex:1;" onclick="closeModal()">Отмена</button>
                    <a href="/del_u/${{user}}" class="btn-add" style="background:#ff7675; flex:1;">Удалить</a>
                </div>`;
            overlay.style.display = 'flex';
        }}

        function openEditModal(user, id, title, cat, text) {{
            content.innerHTML = `
                <h2>Редактирование</h2>
                <form action="/edit/${{user}}/${{id}}" method="post">
                    <input type="text" name="title" value="${{title}}" required>
                    <select name="category">
                        <option ${{cat=='Магазин'?'selected':''}}>Магазин</option>
                        <option ${{cat=='Прогулки'?'selected':''}}>Прогулки</option>
                        <option ${{cat=='Работа'?'selected':''}}>Работа</option>
                        <option ${{cat=='Учеба'?'selected':''}}>Учеба</option>
                        <option ${{cat=='Другое'?'selected':''}}>Другое</option>
                    </select>
                    <textarea name="text" rows="4">${{text}}</textarea>
                    <div class="modal-btns">
                        <button type="button" class="btn-add" style="background:#b2bec3; flex:1;" onclick="closeModal()">Отмена</button>
                        <button type="submit" class="btn-add" style="background:#55efc4; color:#2d3436; flex:1;">Сохранить</button>
                    </div>
                </form>`;
            overlay.style.display = 'flex';
        }}

        function confirmDeleteTask(user, id) {{
            content.innerHTML = `
                <h2>Удалить задачу?</h2>
                <p>Вы не сможете восстановить эту запись.</p>
                <div class="modal-btns">
                    <button class="btn-add" style="background:#b2bec3; flex:1;" onclick="closeModal()">Нет</button>
                    <a href="/del_t/${{user}}/${{id}}" class="btn-add" style="background:#ff7675; flex:1;">Удалить</a>
                </div>`;
            overlay.style.display = 'flex';
        }}
    </script>

    <div class="container-wide">
        <header style="display:flex; justify-content:space-between; align-items:center; margin-bottom:20px; padding-bottom:10px; border-bottom:1px solid rgba(255,255,255,0.1);">
            <h2 style="margin:0;">Задачи: {username}</h2>
            <div>
                <button onclick="confirmExit()" style="background:none; border:none; color:white; cursor:pointer; opacity:0.8;">Выйти</button> | 
                <button onclick="confirmDeleteAcc('{username}')" style="background:none; border:none; color:#ff7675; cursor:pointer;">Удалить аккаунт</button>
            </div>
        </header>

        <div class="profile-grid">
            <aside>
                <form action="/add/{username}" method="post" style="background:rgba(255,255,255,0.05); padding:20px; border-radius:15px;">
                    <h3 style="margin-top:0;">Новая задача</h3>
                    <input type="text" name="title" placeholder="Заголовок" required>
                    <select name="category">
                        <option>Магазин</option>
                        <option>Прогулки</option>
                        <option>Работа</option>
                        <option>Учеба</option>
                        <option>Другое</option>
                    </select>
                    <textarea name="text" placeholder="Детали задачи..." rows="5"></textarea>
                    <button type="submit" class="btn-add" style="width:100%;">Добавить</button>
                </form>
            </aside>

            <main class="task-list">
                {tasks_html if tasks_html else "<div style='text-align:center; margin-top:50px; opacity:0.5;'>Список пуст. Добавьте первую задачу!</div>"}
            </main>
        </div>
    </div>'''


@app.route('/add/<username>', methods=['POST'])
def add(username):
    data[username]['tasks'].append({
        'title': request.form.get('title'),
        'category': request.form.get('category'),
        'text': request.form.get('text'),
        'pinned': False
    })
    return redirect(url_for('profile', username=username))


@app.route('/edit/<username>/<int:tid>', methods=['POST'])
def edit(username, tid):
    t = data[username]['tasks'][tid]
    t['title'] = request.form.get('title')
    t['category'] = request.form.get('category')
    t['text'] = request.form.get('text')
    return redirect(url_for('profile', username=username))


@app.route('/del_t/<username>/<int:tid>')
def del_t(username, tid):
    data[username]['tasks'].pop(tid)
    return redirect(url_for('profile', username=username))


@app.route('/del_u/<username>')
def del_u(username):
    if username in data: del data[username]
    return redirect(url_for('index'))


@app.route('/pin/<username>/<int:tid>')
def pin(username, tid):
    data[username]['tasks'][tid]['pinned'] = not data[username]['tasks'][tid]['pinned']
    return redirect(url_for('profile', username=username))


if __name__ == '__main__':
    app.run(debug=True)