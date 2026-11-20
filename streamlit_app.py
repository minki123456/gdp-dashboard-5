import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="칠교 탐험",
    page_icon="🧩",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Gowun+Dodum&family=Jua&display=swap');
      html, body, [class*="css"] { font-family: 'Gowun Dodum', sans-serif; }
      .stApp { background: #f7f6f2; }
      [data-testid="stHeader"], [data-testid="stToolbar"] { display: none; }
      .block-container { max-width: 1180px; padding-top: 2rem; padding-bottom: 1rem; }
      h1 { font-family: 'Jua', sans-serif; letter-spacing: -1px; color: #242323; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🧩 칠교 탐험")
st.markdown(
    "일곱 조각을 움직이고 돌려서 그림의 윤곽을 채워보세요. 정답은 하나가 아니에요!"
)

game_html = r"""
<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  * { box-sizing: border-box; }
  body { margin: 0; color: #282724; background: transparent; font-family: 'Gowun Dodum', 'Malgun Gothic', sans-serif; }
  .game { padding: 18px; border: 1px solid #e8e4da; border-radius: 22px; background: #fffefa; box-shadow: 0 12px 35px #39311b0b; }
  .toolbar { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin-bottom: 14px; }
  .puzzle-picker, .actions { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; }
  .label { margin-right: 3px; color: #77736b; font-size: 13px; font-weight: 700; }
  button, select { min-height: 38px; padding: 0 13px; border: 1px solid #e5e1d8; border-radius: 11px; color: #3a3832; background: #fff; font: inherit; font-size: 13px; cursor: pointer; transition: .15s ease; }
  button:hover, select:hover { border-color: #bcb4a2; background: #faf8f3; }
  button:focus-visible, select:focus-visible { outline: 3px solid #e7b65d88; outline-offset: 2px; }
  button.primary { color: #fff; background: #2e6557; border-color: #2e6557; }
  button.primary:hover { background: #245346; }
  button:disabled { opacity: .42; cursor: default; }
  .choice.active { color: #fff; background: #df8d4a; border-color: #df8d4a; }
  .board-wrap { position: relative; overflow: hidden; border-radius: 16px; background: #f5f2eb; }
  svg { display: block; width: 100%; height: auto; touch-action: none; user-select: none; }
  .board-grid { fill: url(#grid); }
  .target { fill: #dfddd5; fill-opacity: .55; stroke: #8d887d; stroke-width: 2.5; stroke-dasharray: 8 7; stroke-linejoin: round; }
  .target-label { fill: #8a857a; font-size: 15px; font-weight: 700; letter-spacing: 1px; }
  .piece { cursor: grab; stroke: #ffffffd9; stroke-width: 3; stroke-linejoin: round; filter: drop-shadow(0 3px 2px #30271818); }
  .piece:active { cursor: grabbing; }
  .piece.selected { stroke: #26241f; stroke-width: 4; filter: drop-shadow(0 4px 4px #30271833); }
  .piece-name { fill: #fff; font-size: 13px; font-weight: 700; text-anchor: middle; dominant-baseline: central; pointer-events: none; }
  .zone-label { fill: #aca69a; font-size: 13px; font-weight: 700; letter-spacing: 1.5px; }
  .status { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 13px 3px 0; color: #77736b; font-size: 13px; }
  .status strong { color: #2e6557; }
  .hint { margin-top: 13px; padding: 12px 15px; border-radius: 12px; color: #676257; background: #f7f4ec; font-size: 13px; line-height: 1.6; }
  kbd { display: inline-block; padding: 1px 6px; border: 1px solid #ded9ce; border-radius: 5px; color: #615c51; background: white; font: inherit; font-size: 11px; }
  @media (max-width: 620px) {
    .game { padding: 12px; border-radius: 16px; }
    .toolbar { align-items: flex-start; }
    .actions { width: 100%; }
    .actions button { flex: 1; padding: 0 7px; }
    .status { align-items: flex-start; flex-direction: column; gap: 4px; }
  }
</style>
</head>
<body>
<main class="game">
  <div class="toolbar">
    <div class="puzzle-picker" role="group" aria-label="그림 고르기">
      <span class="label">오늘의 그림</span>
      <button class="choice active" data-puzzle="house" aria-pressed="true">집</button>
      <button class="choice" data-puzzle="fish" aria-pressed="false">물고기</button>
      <button class="choice" data-puzzle="boat" aria-pressed="false">배</button>
      <button class="choice" data-puzzle="rocket" aria-pressed="false">로켓</button>
    </div>
    <div class="actions">
      <button id="rotate" title="선택한 조각을 45도 회전 (R)">↻ 회전</button>
      <button id="flip" title="선택한 조각 뒤집기 (F)">⇄ 뒤집기</button>
      <button id="reset" class="primary">다시 시작</button>
    </div>
  </div>
  <div class="board-wrap">
    <svg id="board" viewBox="0 0 1000 570" role="application" aria-label="칠교놀이 보드. 조각을 드래그해서 옮겨보세요.">
      <defs>
        <pattern id="grid" width="30" height="30" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="1" fill="#d9d4c9"/>
        </pattern>
      </defs>
      <rect width="1000" height="570" class="board-grid"/>
      <text x="255" y="58" text-anchor="middle" class="zone-label">그림을 완성해 보세요</text>
      <text x="745" y="58" text-anchor="middle" class="zone-label">칠교 조각 7개</text>
      <g id="target"></g>
      <g id="pieces"></g>
    </svg>
  </div>
  <div class="status">
    <span id="selection">조각을 눌러 선택한 뒤 드래그해 보세요.</span>
    <span><strong id="used-count">0</strong> / 7 조각을 그림 쪽으로 옮겼어요</span>
  </div>
  <div class="hint">
    <strong>놀이 방법</strong> 조각을 드래그해 그림 안에 놓아보세요. 선택한 조각은 <kbd>회전</kbd> 버튼이나
    <kbd>R</kbd> 키로 돌리고, <kbd>뒤집기</kbd> 버튼이나 <kbd>F</kbd> 키로 뒤집을 수 있어요.
    조각이 잘 안 보이면 눌러서 선택해 주세요.
  </div>
</main>
<script>
(() => {
  const svg = document.getElementById('board');
  const piecesLayer = document.getElementById('pieces');
  const targetLayer = document.getElementById('target');
  const selectionLabel = document.getElementById('selection');
  const usedCount = document.getElementById('used-count');
  const rotateButton = document.getElementById('rotate');
  const flipButton = document.getElementById('flip');
  const puzzles = {
    house: { name: '집', path: 'M 105 276 L 255 145 L 405 276 L 405 420 L 105 420 Z' },
    fish: { name: '물고기', path: 'M 100 285 L 205 190 L 205 235 L 370 235 L 410 190 L 455 285 L 410 380 L 370 335 L 205 335 L 205 380 Z' },
    boat: { name: '배', path: 'M 95 315 L 415 315 L 365 405 L 155 405 Z M 245 115 L 255 115 L 255 300 L 245 300 Z M 230 130 L 125 280 L 230 280 Z M 270 155 L 380 280 L 270 280 Z' },
    rocket: { name: '로켓', path: 'M 245 135 Q 330 195 330 300 L 330 355 L 365 405 L 315 390 L 255 425 L 195 390 L 145 405 L 180 355 L 180 300 Q 180 195 245 135 Z M 205 315 A 40 40 0 1 0 285 315 A 40 40 0 1 0 205 315 Z' }
  };
  const shapes = [
    { name: '큰 삼각형', points: '0,0 132,0 0,132', width: 132, height: 132, color: '#e98952' },
    { name: '큰 삼각형', points: '0,0 132,0 0,132', width: 132, height: 132, color: '#e4a344' },
    { name: '중간 삼각형', points: '0,0 93,0 0,93', width: 93, height: 93, color: '#5e9d8a' },
    { name: '작은 삼각형', points: '0,0 66,0 0,66', width: 66, height: 66, color: '#738dc2' },
    { name: '작은 삼각형', points: '0,0 66,0 0,66', width: 66, height: 66, color: '#9b7bb5' },
    { name: '정사각형', points: '0,0 66,0 66,66 0,66', width: 66, height: 66, color: '#d46b76' },
    { name: '평행사변형', points: '0,0 66,0 132,66 66,66', width: 132, height: 66, color: '#5e9db5' }
  ];
  const startPositions = [
    [555, 112], [715, 126], [570, 285], [720, 287],
    [565, 418], [700, 410], [825, 285]
  ];
  let selected = null;
  let activePuzzle = 'house';
  let drag = null;
  let pieces = [];

  function createPieces() {
    piecesLayer.replaceChildren();
    selected = null;
    pieces = shapes.map((shape, index) => {
      const group = document.createElementNS('http://www.w3.org/2000/svg', 'g');
      group.setAttribute('class', 'piece');
      group.setAttribute('tabindex', '0');
      group.setAttribute('role', 'button');
      group.setAttribute('aria-label', `${shape.name} 조각`);
      const polygon = document.createElementNS('http://www.w3.org/2000/svg', 'polygon');
      polygon.setAttribute('points', shape.points);
      polygon.setAttribute('fill', shape.color);
      group.appendChild(polygon);
      const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      text.setAttribute('x', String(shape.width / 2));
      text.setAttribute('y', String(shape.height / 2));
      text.setAttribute('class', 'piece-name');
      text.textContent = String(index + 1);
      group.appendChild(text);
      const piece = { ...shape, group, x: startPositions[index][0], y: startPositions[index][1], rotation: 0, flipped: false, index };
      group.addEventListener('pointerdown', event => beginDrag(event, piece));
      group.addEventListener('keydown', event => {
        if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); selectPiece(piece); }
      });
      piecesLayer.appendChild(group);
      renderPiece(piece);
      return piece;
    });
    updateStatus();
  }

  function renderPiece(piece) {
    piece.group.setAttribute('transform',
      `translate(${piece.x} ${piece.y}) rotate(${piece.rotation} ${piece.width / 2} ${piece.height / 2}) scale(${piece.flipped ? -1 : 1} 1) translate(${piece.flipped ? -piece.width : 0} 0)`);
  }

  function selectPiece(piece) {
    if (selected) selected.group.classList.remove('selected');
    selected = piece;
    if (selected) selected.group.classList.add('selected');
    rotateButton.disabled = !selected;
    flipButton.disabled = !selected;
    updateStatus();
  }

  function pointFromEvent(event) {
    const point = svg.createSVGPoint();
    point.x = event.clientX;
    point.y = event.clientY;
    return point.matrixTransform(svg.getScreenCTM().inverse());
  }

  function beginDrag(event, piece) {
    if (event.button !== 0) return;
    event.preventDefault();
    selectPiece(piece);
    piecesLayer.appendChild(piece.group);
    const point = pointFromEvent(event);
    drag = { piece, dx: point.x - piece.x, dy: point.y - piece.y };
    piece.group.setPointerCapture(event.pointerId);
  }

  function movePiece(event) {
    if (!drag) return;
    const point = pointFromEvent(event);
    drag.piece.x = Math.max(12, Math.min(988 - drag.piece.width, point.x - drag.dx));
    drag.piece.y = Math.max(75, Math.min(558 - drag.piece.height, point.y - drag.dy));
    renderPiece(drag.piece);
    updateStatus();
  }

  function endDrag() { drag = null; }
  function updateStatus() {
    selectionLabel.textContent = selected ? `${selected.name} 조각을 선택했어요 · ${selected.rotation}°` : '조각을 눌러 선택한 뒤 드래그해 보세요.';
    const count = pieces.filter(piece => piece.x < 490).length;
    usedCount.textContent = String(count);
  }

  function drawTarget() {
    targetLayer.replaceChildren();
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('d', puzzles[activePuzzle].path);
    path.setAttribute('class', 'target');
    targetLayer.appendChild(path);
  }

  function reset() {
    activePuzzle = document.querySelector('.choice.active')?.dataset.puzzle || 'house';
    drawTarget();
    createPieces();
  }

  rotateButton.addEventListener('click', () => {
    if (!selected) return;
    selected.rotation = (selected.rotation + 45) % 360;
    renderPiece(selected);
    updateStatus();
  });
  flipButton.addEventListener('click', () => {
    if (!selected) return;
    selected.flipped = !selected.flipped;
    renderPiece(selected);
  });
  document.getElementById('reset').addEventListener('click', reset);
  document.querySelectorAll('.choice').forEach(button => button.addEventListener('click', () => {
    document.querySelectorAll('.choice').forEach(choice => {
      choice.classList.remove('active');
      choice.setAttribute('aria-pressed', 'false');
    });
    button.classList.add('active');
    button.setAttribute('aria-pressed', 'true');
    activePuzzle = button.dataset.puzzle;
    drawTarget();
    updateStatus();
  }));
  svg.addEventListener('pointermove', movePiece);
  svg.addEventListener('pointerup', endDrag);
  svg.addEventListener('pointercancel', endDrag);
  svg.addEventListener('click', event => {
    if (event.target === svg || event.target.classList.contains('board-grid')) selectPiece(null);
  });
  document.addEventListener('keydown', event => {
    if (!selected || event.target.tagName === 'BUTTON') return;
    if (event.key.toLowerCase() === 'r') rotateButton.click();
    if (event.key.toLowerCase() === 'f') flipButton.click();
    const moves = { ArrowLeft: [-8, 0], ArrowRight: [8, 0], ArrowUp: [0, -8], ArrowDown: [0, 8] };
    if (moves[event.key]) {
      event.preventDefault();
      selected.x = Math.max(12, Math.min(988 - selected.width, selected.x + moves[event.key][0]));
      selected.y = Math.max(75, Math.min(558 - selected.height, selected.y + moves[event.key][1]));
      renderPiece(selected);
      updateStatus();
    }
    if (event.key === 'Escape') selectPiece(null);
  });
  rotateButton.disabled = true;
  flipButton.disabled = true;
  reset();
})();
</script>
</body>
</html>
"""

components.html(game_html, height=800, scrolling=False)
