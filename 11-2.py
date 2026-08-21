from flask import Flask, render_template_string, request, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)

# 데이터 저장 파일 경로 (서버 실행 시 자동 생성됨)
DATA_FILE = 'class_data.json'
ADMIN_PASSWORD = "1234"  # 선생님 관리자 비밀번호

# 초기 데이터 구조
default_data = {
    "schedules": [],
    "board": [],
    "gallery": [],
    "subject_chem": [],
    "subject_soc": [],
    "subject_jp": [],
    "subject_code": []
}

# 데이터 불러오기
def load_data():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(default_data, f, ensure_ascii=False, indent=4)
        return default_data
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

# 데이터 저장하기
def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# [API] 전체 데이터 조회
@app.route('/api/data', methods=['GET'])
def get_all_data():
    return jsonify(load_data())

# [API] 글/일정 추가
@app.route('/api/add/<category>', methods=['POST'])
def add_item(category):
    req_data = request.json
    data = load_data()
    
    if category in data:
        new_item = {
            "id": int(datetime.now().timestamp() * 1000),
            "date": datetime.now().strftime("%Y-%m-%d"),
            "pinned": False,
            **req_data
        }
        data[category].append(new_item)
        save_data(data)
        return jsonify({"success": True, "item": new_item})
    
    return jsonify({"success": False, "message": "유효하지 않은 카테고리입니다."}), 400

# [API] 관리자 기능 (삭제 / 고정)
@app.route('/api/admin/<action>', methods=['POST'])
def admin_action(action):
    req_data = request.json
    password = req_data.get('password')
    category = req_data.get('category')
    item_id = req_data.get('id')

    if password != ADMIN_PASSWORD:
        return jsonify({"success": False, "message": "비밀번호가 올바르지 않습니다."}), 403

    data = load_data()
    if category in data:
        if action == 'delete':
            data[category] = [item for item in data[category] if item['id'] != item_id]
        elif action == 'pin':
            for item in data[category]:
                if item['id'] == item_id:
                    item['pinned'] = not item.get('pinned', False)
        save_data(data)
        return jsonify({"success": True})

    return jsonify({"success": False, "message": "처리 실패"}), 400

# [메인] 웹 화면 렌더링
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


# -------------------------------------------------------------------
# 프론트엔드 HTML / CSS / JS (파이썬 서버와 통신하도록 변경됨)
# -------------------------------------------------------------------
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>11학년 2반 학급 웹사이트</title>
  <style>
    :root {
      --primary-color: #6366f1; 
      --primary-dark: #4f46e5;
      --bg-color: #f8fafc;
      --card-bg: #ffffff;
      --text-color: #0f172a;
      --text-light: #64748b;
      --accent-color: #f43f5e;
      --border-radius: 16px;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Pretendard', -apple-system, sans-serif; }
    body { background-color: var(--bg-color); color: var(--text-color); line-height: 1.6; min-height: 100vh; display: flex; flex-direction: column; }

    header { 
      background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%); 
      color: white; text-align: center; padding: 2.5rem 1rem; 
      box-shadow: 0 4px 20px rgba(99, 102, 241, 0.15);
    }
    header h1 { font-size: 2.2rem; font-weight: 800; letter-spacing: -0.5px; margin-bottom: 0.3rem; }

    .admin-bar { background: #0f172a; color: white; padding: 0.5rem 1rem; text-align: right; font-size: 0.85rem; display: flex; justify-content: flex-end; align-items: center; gap: 10px; }
    .admin-btn { background: #334155; color: white; border: none; padding: 0.3rem 0.8rem; border-radius: 6px; cursor: pointer; font-weight: bold; }

    .container { max-width: 1000px; margin: 2rem auto; padding: 0 1rem; flex: 1; width: 100%; }
    .page { display: none; animation: fadeIn 0.3s ease-out; }
    .page.active { display: block; }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }

    .back-btn { display: inline-flex; background: #ffffff; color: var(--text-color); border: 1px solid #e2e8f0; padding: 0.5rem 1rem; border-radius: 30px; font-weight: 600; cursor: pointer; margin-bottom: 1.5rem; }
    .add-btn { background: var(--primary-color); color: white; border: none; padding: 0.4rem 0.9rem; border-radius: 20px; font-weight: bold; font-size: 0.85rem; cursor: pointer; }
    .action-btn { background: var(--primary-color); color: white; border: none; padding: 0.7rem 1.4rem; border-radius: 8px; cursor: pointer; font-weight: bold; width: 100%; }

    .content-box { background: var(--card-bg); border-radius: var(--border-radius); padding: 2rem; box-shadow: 0 4px 15px rgba(0,0,0,0.03); margin-bottom: 1rem; border: 1px solid #f1f5f9; }
    .content-box h2 { font-size: 1.5rem; color: #1e293b; margin-bottom: 1.5rem; border-bottom: 2px solid #f1f5f9; padding-bottom: 0.8rem; display: flex; justify-content: space-between; align-items: center; }

    .dashboard-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1.5rem; }
    .dash-card { background: var(--card-bg); border-radius: var(--border-radius); padding: 1.5rem; box-shadow: 0 4px 12px rgba(0,0,0,0.03); border: 1px solid #e2e8f0; display: flex; flex-direction: column; }
    .dash-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; padding-bottom: 0.8rem; border-bottom: 1px solid #f1f5f9; }
    .dash-more { font-size: 0.85rem; color: var(--primary-color); font-weight: 600; cursor: pointer; background: #eef2ff; padding: 0.3rem 0.8rem; border-radius: 20px; border: none; }
    
    .dash-content { flex: 1; font-size: 0.95rem; color: var(--text-light); }
    .dash-list { list-style: none; }
    .dash-list li { padding: 0.6rem 0; border-bottom: 1px dashed #f1f5f9; display: flex; justify-content: space-between; align-items: center; }
    .empty-msg { color: #94a3b8; font-size: 0.9rem; text-align: center; padding: 1.5rem 0; }

    .subject-badge { background: #e0e7ff; color: var(--primary-dark); padding: 0.15rem 0.5rem; border-radius: 6px; font-weight: 700; font-size: 0.75rem; margin-right: 0.5rem; }
    .pin-badge { background: var(--accent-color); color: white; padding: 0.15rem 0.5rem; border-radius: 4px; font-size: 0.75rem; margin-right: 0.5rem; font-weight: bold; }

    .subject-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; }
    .subject-card { padding: 1.2rem; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; cursor: pointer; }

    .post-item { background: #fff; border: 1px solid #e2e8f0; padding: 1.2rem; border-radius: 12px; margin-bottom: 1rem; }
    .post-item.pinned { border: 2px solid var(--primary-color); background: #faf5ff; }
    .post-header { display: flex; justify-content: space-between; font-size: 0.85rem; color: #64748b; margin-bottom: 0.5rem; }
    .post-title { font-size: 1.1rem; font-weight: 700; color: #0f172a; margin-bottom: 0.4rem; }
    .post-desc { color: #334155; white-space: pre-wrap; font-size: 0.95rem; }

    .admin-controls { margin-top: 0.8rem; display: none; gap: 8px; justify-content: flex-end; }
    .admin-mode .admin-controls { display: flex; }
    .btn-sm { padding: 0.3rem 0.6rem; font-size: 0.8rem; border-radius: 6px; border: none; cursor: pointer; font-weight: 600; }
    .btn-pin { background: #f59e0b; color: white; }
    .btn-del { background: #ef4444; color: white; }

    .meal-card { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 1.5rem; text-align: center; font-size: 1.05rem; line-height: 1.8; }
    .highlight-text { color: var(--primary-dark); font-weight: 800; font-size: 1.1rem; margin-bottom: 0.5rem; display: block; }
    .birthday-badge { background-color: #fff; border: 1px solid #e2e8f0; border-left: 5px solid var(--accent-color); padding: 1rem; margin-bottom: 0.5rem; border-radius: 8px; }

    .modal-overlay { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(15, 23, 42, 0.5); backdrop-filter: blur(4px); z-index: 1000; justify-content: center; align-items: center; }
    .modal-overlay.active { display: flex; }
    .modal-content { background: white; padding: 2rem; border-radius: var(--border-radius); width: 90%; max-width: 500px; position: relative; }
    .modal-header { font-size: 1.3rem; font-weight: bold; margin-bottom: 1.2rem; display: flex; justify-content: space-between; }
    .modal-close { background: none; border: none; font-size: 1.5rem; cursor: pointer; color: #94a3b8; }
    .modal-body input, .modal-body textarea { width: 100%; padding: 0.75rem; margin-bottom: 0.8rem; border: 1px solid #cbd5e1; border-radius: 8px; }

    footer { text-align: center; padding: 2rem; color: #94a3b8; font-size: 0.9rem; margin-top: auto; }
  </style>
</head>
<body class="user-mode">

  <div class="admin-bar">
    <span id="admin-status">현재 모드: 👩‍🎓 학생 모드</span>
    <button class="admin-btn" onclick="toggleAdmin()">선생님(관리자) 접속</button>
  </div>

  <header>
    <h1>11학년 2반</h1>
    <p>파이썬 서버와 연결된 실시간 학급 웹사이트입니다</p>
  </header>

  <div class="container">
    <div id="home" class="page active">
      <div class="dashboard-grid">
        <div class="dash-card">
          <div class="dash-header">
            <h3>📅 주요 학급 일정</h3>
            <div>
              <button class="add-btn" onclick="openModal('schedules')">+ 작성</button>
              <button class="dash-more" onclick="navigateTo('schedule')">전체보기</button>
            </div>
          </div>
          <div class="dash-content" id="dash-schedule-preview"></div>
        </div>

        <div class="dash-card">
          <div class="dash-header">
            <h3>🍱 오늘의 급식</h3>
            <button class="dash-more" onclick="navigateTo('meal')">내일/월간</button>
          </div>
          <div class="dash-content" style="text-align: center; padding-top: 0.5rem;">
            <span class="highlight-text">[오늘 점심]</span>
            발아현미밥 · 돈육김치찌개<br>수제치즈돈까스 · 마카로니콘샐러드<br>깍두기 · 멜론
          </div>
        </div>

        <div class="dash-card">
          <div class="dash-header">
            <h3>📚 선택과목 안내</h3>
            <button class="dash-more" onclick="navigateTo('subjects')">과목 전체</button>
          </div>
          <div class="dash-content">
            <ul class="dash-list">
              <li style="cursor:pointer;" onclick="navigateTo('subject-chem')"><span><span class="subject-badge">화학 I</span> 공지 바로가기</span> <span>›</span></li>
              <li style="cursor:pointer;" onclick="navigateTo('subject-soc')"><span><span class="subject-badge">사회·문화</span> 공지 바로가기</span> <span>›</span></li>
              <li style="cursor:pointer;" onclick="navigateTo('subject-jp')"><span><span class="subject-badge">일본어 I</span> 공지 바로가기</span> <span>›</span></li>
              <li style="cursor:pointer;" onclick="navigateTo('subject-code')"><span><span class="subject-badge">프로그래밍</span> 공지 바로가기</span> <span>›</span></li>
            </ul>
          </div>
        </div>

        <div class="dash-card">
          <div class="dash-header">
            <h3>🎂 이번 달 생일</h3>
            <button class="dash-more" onclick="navigateTo('birthday')">전체보기</button>
          </div>
          <div class="dash-content">
            <ul class="dash-list">
              <li><span><strong>8월 12일</strong></span> <span>김철수 🎉</span></li>
              <li><span><strong>8월 25일</strong></span> <span>이영희 🎉</span></li>
            </ul>
          </div>
        </div>

        <div class="dash-card" style="background: #f8fafc; border: 2px dashed #cbd5e1; align-items: center; justify-content: center; cursor: pointer;" onclick="navigateTo('gallery')">
          <h3 style="color: #475569; font-size: 1.1rem;">📸 학급 사진첩 (활동 기록)</h3>
        </div>
        <div class="dash-card" style="background: #f8fafc; border: 2px dashed #cbd5e1; align-items: center; justify-content: center; cursor: pointer;" onclick="navigateTo('board')">
          <h3 style="color: #475569; font-size: 1.1rem;">📮 익명 건의함 글쓰기</h3>
        </div>
      </div>
    </div>

    <!-- 서브 페이지 생략 없이 렌더링 영역 유지 -->
    <div id="schedule" class="page"><button class="back-btn" onclick="navigateTo('home')">← 대시보드</button><div class="content-box"><h2><span>📅 학급 일정</span><button class="add-btn" onclick="openModal('schedules')">+ 일정 등록</button></h2><div id="schedule-list"></div></div></div>
    <div id="subjects" class="page"><button class="back-btn" onclick="navigateTo('home')">← 대시보드</button><div class="content-box"><h2>📚 선택과목 안내</h2><div class="subject-grid"><div class="subject-card" onclick="navigateTo('subject-chem')"><h4>🧪 화학 I ›</h4><p id="sub-preview-chem">조회 중...</p></div><div class="subject-card" onclick="navigateTo('subject-soc')"><h4>🌍 사회·문화 ›</h4><p id="sub-preview-soc">조회 중...</p></div><div class="subject-card" onclick="navigateTo('subject-jp')"><h4>🏮 일본어 I ›</h4><p id="sub-preview-jp">조회 중...</p></div><div class="subject-card" onclick="navigateTo('subject-code')"><h4>💻 프로그래밍 ›</h4><p id="sub-preview-code">조회 중...</p></div></div></div></div>
    
    <div id="subject-chem" class="page"><button class="back-btn" onclick="navigateTo('subjects')">← 과목 목록</button><div class="content-box"><h2><span>🧪 화학 I 공지</span><button class="add-btn" onclick="openModal('subject_chem')">+ 공지 등록</button></h2><div id="chem-list"></div></div></div>
    <div id="subject-soc" class="page"><button class="back-btn" onclick="navigateTo('subjects')">← 과목 목록</button><div class="content-box"><h2><span>🌍 사회·문화 공지</span><button class="add-btn" onclick="openModal('subject_soc')">+ 공지 등록</button></h2><div id="soc-list"></div></div></div>
    <div id="subject-jp" class="page"><button class="back-btn" onclick="navigateTo('subjects')">← 과목 목록</button><div class="content-box"><h2><span>🏮 일본어 I 공지</span><button class="add-btn" onclick="openModal('subject_jp')">+ 공지 등록</button></h2><div id="jp-list"></div></div></div>
    <div id="subject-code" class="page"><button class="back-btn" onclick="navigateTo('subjects')">← 과목 목록</button><div class="content-box"><h2><span>💻 프로그래밍 공지</span><button class="add-btn" onclick="openModal('subject_code')">+ 공지 등록</button></h2><div id="code-list"></div></div></div>

    <div id="meal" class="page"><button class="back-btn" onclick="navigateTo('home')">← 대시보드</button><div class="content-box"><h2>🍱 급식실</h2><div class="meal-card"><span class="highlight-text">[오늘 점심]</span>발아현미밥 · 돈육김치찌개 · 수제치즈돈까스 · 마카로니콘샐러드 · 깍두기 · 멜론</div></div></div>
    <div id="birthday" class="page"><button class="back-btn" onclick="navigateTo('home')">← 대시보드</button><div class="content-box"><h2>🎂 생일 축하판</h2><div class="birthday-badge"><strong>8월 12일</strong> : 김철수</div><div class="birthday-badge"><strong>8월 25일</strong> : 이영희</div></div></div>
    <div id="gallery" class="page"><button class="back-btn" onclick="navigateTo('home')">← 대시보드</button><div class="content-box"><h2><span>📸 학급 사진첩</span><button class="add-btn" onclick="openModal('gallery')">+ 사진 등록</button></h2><div id="gallery-list"></div></div></div>
    <div id="board" class="page"><button class="back-btn" onclick="navigateTo('home')">← 대시보드</button><div class="content-box"><h2><span>📮 익명 건의함</span><button class="add-btn" onclick="openModal('board')">+ 건의하기</button></h2><div id="board-list"></div></div></div>
  </div>

  <div class="modal-overlay" id="modal">
    <div class="modal-content">
      <div class="modal-header"><span id="modal-title">글쓰기</span><button class="modal-close" onclick="closeModal()">✕</button></div>
      <div class="modal-body" id="modal-body"></div>
    </div>
  </div>

  <footer><p>&copy; 2026 11학년 2반. All rights reserved.</p></footer>

  <script>
    let adminPassword = "";
    let serverData = {};
    let currentCategory = "";

    function toggleAdmin() {
      if (!adminPassword) {
        const pw = prompt("선생님 비밀번호 입력 (기본: 1234)");
        if (pw) {
          adminPassword = pw;
          document.body.classList.add('admin-mode');
          document.getElementById('admin-status').innerText = "현재 모드: 👨‍🏫 선생님 (삭제/고정 가능)";
        }
      } else {
        adminPassword = "";
        document.body.classList.remove('admin-mode');
        document.getElementById('admin-status').innerText = "현재 모드: 👩‍🎓 학생 모드";
      }
    }

    function navigateTo(pageId) {
      document.querySelectorAll('.page').forEach(page => page.classList.remove('active'));
      document.getElementById(pageId).classList.add('active');
      window.scrollTo(0, 0);
    }

    // 파이썬 서버 데이터 요청
    async function fetchServerData() {
      const res = await fetch('/api/data');
      serverData = await res.json();
      renderAll();
    }

    function openModal(category) {
      currentCategory = category;
      const modal = document.getElementById('modal');
      const title = document.getElementById('modal-title');
      const body = document.getElementById('modal-body');

      if (category === 'schedules') {
        title.innerText = '📅 학급 일정 추가';
        body.innerHTML = `
          <input type="text" id="m-subject" placeholder="과목/구분 (예: 수학, 행사)">
          <input type="text" id="m-title" placeholder="일정 제목">
          <input type="date" id="m-date">
          <input type="text" id="m-author" placeholder="작성자 이름">
          <button class="action-btn" onclick="submitData({subject: m('m-subject').value||'공통', title: m('m-title').value, date: m('m-date').value, author: m('m-author').value||'익명'})">등록하기</button>
        `;
      } else if (category.startsWith('subject_')) {
        title.innerText = '📚 과목 공지 작성';
        body.innerHTML = `
          <input type="text" id="m-title" placeholder="공지 제목">
          <textarea id="m-content" placeholder="내용"></textarea>
          <input type="text" id="m-author" placeholder="작성자 이름">
          <button class="action-btn" onclick="submitData({title: m('m-title').value, content: m('m-content').value, author: m('m-author').value||'익명'})">등록하기</button>
        `;
      } else if (category === 'gallery') {
        title.innerText = '📸 사진/기록 추가';
        body.innerHTML = `
          <input type="text" id="m-title" placeholder="제목">
          <textarea id="m-content" placeholder="설명"></textarea>
          <button class="action-btn" onclick="submitData({title: m('m-title').value, desc: m('m-content').value})">등록하기</button>
        `;
      } else if (category === 'board') {
        title.innerText = '📮 건의함 작성';
        body.innerHTML = `
          <input type="text" id="m-title" placeholder="제목">
          <textarea id="m-content" placeholder="내용"></textarea>
          <input type="text" id="m-author" placeholder="작성자 이름 (익명 가능)">
          <button class="action-btn" onclick="submitData({title: m('m-title').value, content: m('m-content').value, author: m('m-author').value||'익명'})">제출하기</button>
        `;
      }
      modal.classList.add('active');
    }

    const m = (id) => document.getElementById(id);
    function closeModal() { document.getElementById('modal').classList.remove('active'); }

    async function submitData(payload) {
      if(!payload.title && !payload.subject) return alert('필수 입력 항목이 누락되었습니다.');
      await fetch(`/api/add/${currentCategory}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      closeModal();
      fetchServerData();
    }

    async function adminAction(action, category, id) {
      if (!adminPassword) return alert("선생님 관리자 로그인이 필요합니다.");
      await fetch(`/api/admin/${action}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ password: adminPassword, category, id })
      });
      fetchServerData();
    }

    function renderAll() {
      // 1. 일정 렌더링
      const schedules = (serverData.schedules || []).sort((a,b) => b.pinned - a.pinned || b.id - a.id);
      document.getElementById('schedule-list').innerHTML = schedules.map(item => `
        <div class="post-item ${item.pinned ? 'pinned' : ''}">
          <div class="post-header"><span><span class="subject-badge">${item.subject}</span> ${item.author}</span><span>📅 ${item.date}</span></div>
          <div class="post-title">${item.title}</div>
          <div class="admin-controls">
            <button class="btn-sm btn-pin" onclick="adminAction('pin', 'schedules', ${item.id})">상단고정</button>
            <button class="btn-sm btn-del" onclick="adminAction('delete', 'schedules', ${item.id})">삭제</button>
          </div>
        </div>
      `).join('') || '<div class="empty-msg">일정이 없습니다.</div>';

      document.getElementById('dash-schedule-preview').innerHTML = '<ul class="dash-list">' + schedules.slice(0,3).map(item => `
        <li><span><span class="subject-badge">${item.subject}</span> <strong>${item.title}</strong></span><span>${item.date}</span></li>
      `).join('') + '</ul>';

      // 2. 과목 렌더링
      ['chem', 'soc', 'jp', 'code'].forEach(sub => {
        const key = `subject_${sub}`;
        const list = (serverData[key] || []).sort((a,b) => b.pinned - a.pinned || b.id - a.id);
        const el = document.getElementById(`${sub}-list`);
        if(el) {
          el.innerHTML = list.map(item => `
            <div class="post-item ${item.pinned ? 'pinned' : ''}">
              <div class="post-header"><span>작성자: ${item.author}</span><span>${item.date}</span></div>
              <div class="post-title">${item.title}</div>
              <div class="post-desc">${item.content}</div>
              <div class="admin-controls">
                <button class="btn-sm btn-pin" onclick="adminAction('pin', '${key}', ${item.id})">상단고정</button>
                <button class="btn-sm btn-del" onclick="adminAction('delete', '${key}', ${item.id})">삭제</button>
              </div>
            </div>
          `).join('') || '<div class="empty-msg">공지사항이 없습니다.</div>';
        }
        const pEl = document.getElementById(`sub-preview-${sub}`);
        if(pEl) pEl.innerText = list.length > 0 ? `최신: ${list[0].title}` : '등록된 공지 없음';
      });
    }

    window.onload = fetchServerData;
  </script>
</body>
</html>
"""

if __name__ == '__main__':
    # Streamlit Cloud 환경 내 리로더/스레드 충돌을 방지하도록 설정 조정
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
