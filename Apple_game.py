import streamlit as st
import json
from datetime import datetime, timedelta
from collections import defaultdict

st.set_page_config(page_title="PnT 사과 게임", layout="wide")

# 세션 상태 초기화
if 'page' not in st.session_state:
    st.session_state.page = 'leaderboard'
if 'username' not in st.session_state:
    st.session_state.username = ''
if 'leaderboard_mode' not in st.session_state:
    st.session_state.leaderboard_mode = 'daily'  # 'daily' or 'monthly'
if 'date_offset' not in st.session_state:
    st.session_state.date_offset = 0  # 0 = 오늘/이번달, -1 = 어제/지난달

def load_all_logs():
    """모든 게임 로그 불러오기"""
    try:
        with open('game_logs.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

def save_game_log(username, score):
    """게임 로그 저장 (같은 날짜의 유저별 최고 점수만 유지)"""
    try:
        logs = load_all_logs()
        today = datetime.now().strftime('%Y-%m-%d')
        month = datetime.now().strftime('%Y-%m')
        
        # 기존 로그에서 같은 날짜, 같은 유저의 기록 찾기
        existing_log = None
        for i, log in enumerate(logs):
            if log.get('date') == today and log.get('username') == username:
                existing_log = i
                break
        
        new_entry = {
            'username': username,
            'score': score,
            'timestamp': datetime.now().isoformat(),
            'date': today,
            'month': month
        }
        
        # 같은 날짜의 기록이 있으면
        if existing_log is not None:
            # 새 점수가 더 높으면 교체, 아니면 무시
            if score > logs[existing_log]['score']:
                logs[existing_log] = new_entry
        else:
            # 새 기록 추가
            logs.append(new_entry)
        
        with open('game_logs.json', 'w', encoding='utf-8') as f:
            json.dump(logs, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        st.error(f"저장 실패: {e}")
        return False

def get_daily_leaderboard(target_date):
    """특정 날짜의 일간 리더보드 (유저별 최고 점수)"""
    logs = load_all_logs()
    date_str = target_date.strftime('%Y-%m-%d')
    
    # 해당 날짜의 로그만 필터링
    daily_logs = [log for log in logs if log.get('date') == date_str]
    
    # 유저별 최고 점수만 추출
    user_best = {}
    for log in daily_logs:
        username = log['username']
        score = log['score']
        if username not in user_best or score > user_best[username]['score']:
            user_best[username] = {
                'username': username,
                'score': score,
                'timestamp': log['timestamp']
            }
    
    # 점수 순으로 정렬
    return sorted(user_best.values(), key=lambda x: x['score'], reverse=True)[:20]

def get_monthly_leaderboard(target_month):
    """특정 월의 월간 리더보드 (유저별 최고 점수)"""
    logs = load_all_logs()
    month_str = target_month.strftime('%Y-%m')
    
    # 해당 월의 로그만 필터링
    monthly_logs = [log for log in logs if log.get('month') == month_str]
    
    # 유저별 최고 점수만 추출
    user_best = {}
    for log in monthly_logs:
        username = log['username']
        score = log['score']
        if username not in user_best or score > user_best[username]['score']:
            user_best[username] = {
                'username': username,
                'score': score,
                'timestamp': log['timestamp']
            }
    
    # 점수 순으로 정렬
    return sorted(user_best.values(), key=lambda x: x['score'], reverse=True)[:20]

# URL 파라미터 체크 - 게임 종료 후 돌아온 경우
query_params = st.query_params
if 'game_ended' in query_params:
    try:
        final_score = int(query_params.get('score', 0))
        username = query_params.get('user', '')
        if username and final_score >= 0:
            save_game_log(username, final_score)
            st.session_state.page = 'leaderboard'
            st.query_params.clear()
            st.success(f"🎉 {username}님의 {final_score}점이 기록되었습니다!")
            st.rerun()
    except:
        pass

# 리더보드 페이지
if st.session_state.page == 'leaderboard':
    st.title("🍎 PnT 사과 게임")
    
    st.markdown("---")
    
    # 레이아웃: 왼쪽(게임 시작), 오른쪽(리더보드) - 1:1 비율
    left_col, right_col = st.columns([1, 1])
    
    with left_col:
        # 게임 방법
        st.markdown("### 📖 게임 방법")
        st.write("1️⃣ 마우스로 **직사각형 드래그**하여 영역 선택")
        st.write("2️⃣ 선택한 숫자의 합이 **정확히 10**이 되면 제거")
        st.write("3️⃣ **120초 안에** 최대한 많은 점수 획득!")
        st.write("4️⃣ 시간이 끝나면 게임 오버!")
        st.write("")
        st.warning("⚠️ 액자 안에 액자 구조가 보이면 **F5 (새로고침)**을 눌러주세요!")
     
        st.markdown("---")
        
        # 게임 시작 섹션
        username = st.text_input("🏷️ 이름 입력", max_chars=20)
        
        if st.button("🎮 게임 시작", type="primary", use_container_width=True):
            if username.strip():
                st.session_state.username = username.strip()
                st.session_state.page = 'game'
                st.rerun()
            else:
                st.error("이름을 입력해주세요!")   
        st.markdown("---")
        
        # PnT 자매품 광고
        st.markdown("""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 15px; border-radius: 10px; text-align: center; margin-bottom: 20px;">
            <p style="color: white; font-size: 14px; margin: 0;">
                🎯 <b>(광고) PnT 제품 Lion King</b> | 
                <a href="http://12.80.119.54:8501/" target="_blank"
                   style="color: #FFD700; text-decoration: none; font-weight: bold;">
                   여기를 클릭하세요! →
                </a>
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with right_col:
        # 리더보드 모드 선택
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📅 일간", 
                        type="primary" if st.session_state.leaderboard_mode == 'daily' else "secondary",
                        use_container_width=True):
                st.session_state.leaderboard_mode = 'daily'
                st.session_state.date_offset = 0
                st.rerun()
        with col2:
            if st.button("📆 월간", 
                        type="primary" if st.session_state.leaderboard_mode == 'monthly' else "secondary",
                        use_container_width=True):
                st.session_state.leaderboard_mode = 'monthly'
                st.session_state.date_offset = 0
                st.rerun()
        
        st.markdown("---")
        # 날짜/월 네비게이션
        if st.session_state.leaderboard_mode == 'daily':
            target_date = datetime.now() + timedelta(days=st.session_state.date_offset)
            date_display = target_date.strftime('%Y년 %m월 %d일')
            
            col1, col2, col3 = st.columns([1, 3, 1])
            with col1:
                if st.button("◀", use_container_width=True):
                    st.session_state.date_offset -= 1
                    st.rerun()
            with col2:
                st.markdown(f"<h3 style='text-align: center;'>🏆 {date_display}</h3>", unsafe_allow_html=True)
            with col3:
                if st.button("▶", use_container_width=True, disabled=(st.session_state.date_offset >= 0)):
                    st.session_state.date_offset += 1
                    st.rerun()
            
            leaderboard = get_daily_leaderboard(target_date)
            
        else:  # monthly
            target_month = datetime.now() + timedelta(days=st.session_state.date_offset * 30)
            month_display = target_month.strftime('%Y년 %m월')
            
            col1, col2, col3 = st.columns([1, 3, 1])
            with col1:
                if st.button("◀", use_container_width=True):
                    st.session_state.date_offset -= 1
                    st.rerun()
            with col2:
                st.markdown(f"<h3 style='text-align: center;'>🏆 {month_display}</h3>", unsafe_allow_html=True)
            with col3:
                if st.button("▶", use_container_width=True, disabled=(st.session_state.date_offset >= 0)):
                    st.session_state.date_offset += 1
                    st.rerun()
            
            leaderboard = get_monthly_leaderboard(target_month)
        
        # 리더보드 표시
        if leaderboard:
            # 3개 컬럼으로 나누기 - 가로로 1,2,3 / 4,5,6 / ...
            cols = st.columns(3)
            for idx, entry in enumerate(leaderboard):
                col_idx = idx % 3  # 0, 1, 2 반복
                with cols[col_idx]:
                    medal = "🥇" if idx == 0 else "🥈" if idx == 1 else "🥉" if idx == 2 else f"{idx + 1}."
                    timestamp = datetime.fromisoformat(entry['timestamp']).strftime('%m/%d %H:%M')
                    st.markdown(f"""
                    <div style="background:white;padding:10px;margin:3px 0;border-radius:6px;box-shadow:0 2px 4px rgba(0,0,0,0.1);">
                        <b>{medal} {entry['username']}</b><br>
                        <span style="color:#667eea;font-size:18px;font-weight:bold;">{entry['score']}점</span><br>
                        <small style="color:#999;">{timestamp}</small>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("아직 기록이 없습니다!")

# 게임 페이지
elif st.session_state.page == 'game':
    current_url = "window.location.origin + window.location.pathname"
    
    game_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                margin: 0;
                padding: 20px;
                font-family: Arial, sans-serif;
                background: #f5f5f5;
                user-select: none;
            }}
            .container {{
                max-width: 1200px;
                margin: 0 auto;
            }}
            .header {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 10px;
            }}
            .score {{
                font-size: 32px;
                font-weight: bold;
            }}
            .info {{
                text-align: center;
                padding: 10px;
                background: #fff;
                border-radius: 8px;
                margin-bottom: 10px;
                min-height: 30px;
                font-size: 18px;
                font-weight: bold;
            }}
            .grid {{
                display: grid;
                grid-template-columns: repeat(17, 1fr);
                gap: 3px;
                background: white;
                padding: 15px;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                margin-bottom: 20px;
            }}
            .cell {{
                aspect-ratio: 1;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 36px;
                font-weight: bold;
                border-radius: 4px;
                cursor: pointer;
                transition: transform 0.1s;
                color: white;
            }}
            .cell:hover {{
                transform: scale(1.05);
            }}
            .cell.selected {{
                border: 4px solid #4CAF50;
                box-shadow: 0 0 15px rgba(76, 175, 80, 0.6);
                transform: scale(1.1);
            }}
            .cell.empty {{
                background: #f0f0f0;
                cursor: default;
            }}
            .buttons {{
                display: flex;
                gap: 10px;
                margin-top: 20px;
            }}
            .btn {{
                flex: 1;
                padding: 15px;
                font-size: 16px;
                font-weight: bold;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                transition: transform 0.1s;
            }}
            .btn:hover {{
                transform: scale(1.02);
            }}
            .btn-restart {{
                background: #FF6B6B;
                color: white;
            }}
            .btn-home {{
                background: #95a5a6;
                color: white;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div>
                    <div style="font-size: 18px;">플레이어</div>
                    <div style="font-size: 24px;">{st.session_state.username}</div>
                </div>
                <div>
                    <div style="font-size: 18px;">시간</div>
                    <div class="score" id="timer">120</div>
                </div>
                <div>
                    <div style="font-size: 18px;">점수</div>
                    <div class="score" id="score">0</div>
                </div>
            </div>
            
            <div class="info" id="info">드래그하여 직사각형 영역 선택</div>
            
            <div class="grid" id="grid"></div>
            
            <div class="buttons">
                <button class="btn btn-restart" onclick="restartGame()">🔄 다시 시작</button>
                <button class="btn btn-home" onclick="goHome()">🏠 메인으로</button>
            </div>
        </div>
        
        <script>
            const COLORS = {{
                1: '#FF6B6B', 2: '#4ECDC4', 3: '#45B7D1', 4: '#FFA07A',
                5: '#98D8C8', 6: '#F7DC6F', 7: '#BB8FCE', 8: '#85C1E2', 9: '#F8B739'
            }};
            
            const USERNAME = '{st.session_state.username}';
            
            let grid = [];
            let score = 0;
            let selected = [];
            let isDragging = false;
            let startCell = null;
            let timeLeft = 120;
            let timerInterval = null;
            let gameOver = false;
            
            function initGrid() {{
                // 그리드 생성 - 합이 10의 배수가 되도록
                grid = Array(10).fill().map(() => Array(17).fill(0));
                
                // 랜덤 숫자 채우기 (1-9)
                let totalSum = 0;
                for (let i = 0; i < 10; i++) {{
                    for (let j = 0; j < 17; j++) {{
                        grid[i][j] = Math.floor(Math.random() * 9) + 1;
                        totalSum += grid[i][j];
                    }}
                }}
                
                // 합을 10의 배수로 조정
                const remainder = totalSum % 10;
                if (remainder !== 0) {{
                    let adjustment = 10 - remainder;
                    
                    // 여러 셀에 분산해서 조정 (한 셀에서 처리 안함)
                    while (adjustment > 0) {{
                        const randomRow = Math.floor(Math.random() * 10);
                        const randomCol = Math.floor(Math.random() * 17);
                        const currentVal = grid[randomRow][randomCol];
                        
                        // 9 이하로만 증가
                        if (currentVal < 9) {{
                            const addAmount = Math.min(adjustment, 9 - currentVal);
                            grid[randomRow][randomCol] += addAmount;
                            adjustment -= addAmount;
                        }}
                    }}
                    
                    // adjustment가 음수인 경우 (거의 없지만)
                    while (adjustment < 0) {{
                        const randomRow = Math.floor(Math.random() * 10);
                        const randomCol = Math.floor(Math.random() * 17);
                        const currentVal = grid[randomRow][randomCol];
                        
                        // 1 이상으로만 감소
                        if (currentVal > 1) {{
                            const subAmount = Math.min(-adjustment, currentVal - 1);
                            grid[randomRow][randomCol] -= subAmount;
                            adjustment += subAmount;
                        }}
                    }}
                }}
                
                startTimer();
                renderGrid();
            }}
            
            function startTimer() {{
                if (timerInterval) clearInterval(timerInterval);
                timeLeft = 120;
                gameOver = false;
                document.getElementById('timer').textContent = timeLeft;
                
                timerInterval = setInterval(() => {{
                    timeLeft--;
                    document.getElementById('timer').textContent = timeLeft;
                    
                    if (timeLeft <= 0) {{
                        clearInterval(timerInterval);
                        gameOver = true;
                        setTimeout(() => {{
                            alert(`⏰ 시간 종료!\\n최종 점수: ${{score}}점`);
                            const baseUrl = {current_url};
                            window.location.href = baseUrl + '?game_ended=true&score=' + score + '&user=' + encodeURIComponent(USERNAME);
                        }}, 500);
                    }}
                }}, 1000);
            }}
            
            function renderGrid() {{
                const gridEl = document.getElementById('grid');
                gridEl.innerHTML = '';
                
                for (let i = 0; i < 10; i++) {{
                    for (let j = 0; j < 17; j++) {{
                        const cell = document.createElement('div');
                        cell.className = 'cell';
                        cell.dataset.row = i;
                        cell.dataset.col = j;
                        
                        const val = grid[i][j];
                        if (val > 0) {{
                            cell.textContent = val;
                            cell.style.background = COLORS[val];
                            
                            if (isSelected(i, j)) {{
                                cell.classList.add('selected');
                            }}
                        }} else {{
                            cell.classList.add('empty');
                        }}
                        
                        cell.addEventListener('mousedown', startDrag);
                        cell.addEventListener('mouseenter', continueDrag);
                        cell.addEventListener('mouseup', endDrag);
                        
                        gridEl.appendChild(cell);
                    }}
                }}
                
                updateInfo();
            }}
            
            function isSelected(row, col) {{
                return selected.some(([r, c]) => r === row && c === col);
            }}
            
            function startDrag(e) {{
                if (gameOver) return;
                
                const row = parseInt(e.target.dataset.row);
                const col = parseInt(e.target.dataset.col);
                
                isDragging = true;
                startCell = [row, col];
                selected = grid[row][col] > 0 ? [[row, col]] : [];
                renderGrid();
            }}
            
            function continueDrag(e) {{
                if (!isDragging || gameOver) return;
                
                const row = parseInt(e.target.dataset.row);
                const col = parseInt(e.target.dataset.col);
                
                if (!startCell) return;
                
                const [startRow, startCol] = startCell;
                const minRow = Math.min(startRow, row);
                const maxRow = Math.max(startRow, row);
                const minCol = Math.min(startCol, col);
                const maxCol = Math.max(startCol, col);
                
                selected = [];
                for (let i = minRow; i <= maxRow; i++) {{
                    for (let j = minCol; j <= maxCol; j++) {{
                        if (grid[i][j] > 0) {{
                            selected.push([i, j]);
                        }}
                    }}
                }}
                
                renderGrid();
            }}
            
            function endDrag() {{
                if (!isDragging || gameOver) return;
                isDragging = false;
                
                const sum = selected.reduce((acc, [r, c]) => acc + grid[r][c], 0);
                
                if (sum === 10) {{
                    for (const [r, c] of selected) {{
                        grid[r][c] = 0;
                    }}
                    
                    score += selected.length;
                    document.getElementById('score').textContent = score;
                }}
                
                selected = [];
                startCell = null;
                renderGrid();
            }}
            
            function updateInfo() {{
                const info = document.getElementById('info');
                if (selected.length === 0) {{
                    info.textContent = '드래그하여 직사각형 영역 선택';
                    info.style.background = '#fff';
                    info.style.color = '#333';
                }} else {{
                    const sum = selected.reduce((acc, [r, c]) => acc + grid[r][c], 0);
                    if (sum < 10) {{
                        info.textContent = `선택된 합: ${{sum}} / 10 (셀: ${{selected.length}}개)`;
                        info.style.background = '#E3F2FD';
                        info.style.color = '#1976D2';
                    }} else if (sum === 10) {{
                        info.textContent = `✅ 완성! 마우스를 놓으세요 (셀: ${{selected.length}}개)`;
                        info.style.background = '#C8E6C9';
                        info.style.color = '#388E3C';
                    }} else {{
                        info.textContent = `❌ 10 초과! (현재: ${{sum}})`;
                        info.style.background = '#FFCDD2';
                        info.style.color = '#D32F2F';
                    }}
                }}
            }}
            
            function restartGame() {{
                window.location.reload();
            }}
            
            function goHome() {{
                if (timerInterval) clearInterval(timerInterval);
                const baseUrl = {current_url};
                window.location.href = baseUrl;
            }}
            
            document.addEventListener('mouseup', endDrag);
            
            initGrid();
        </script>
    </body>
    </html>
    """
    
    st.components.v1.html(game_html, height=1000, scrolling=False)