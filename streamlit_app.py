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
      html, body, [class*="css"] { font-family: 'Jua', sans-serif; }
      .stApp { background: linear-gradient(135deg, #fff9ef, #fff4d4 55%, #fffbed); }
      [data-testid="stHeader"], [data-testid="stToolbar"] { display: none; }
      .block-container { max-width: 1180px; padding-top: 2rem; padding-bottom: 1rem; }
      h1 { font-family: 'Jua', sans-serif; letter-spacing: -1px; color: #665370; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🧩 칠교 탐험")
st.markdown(
    "일곱 조각을 움직이고 돌려서 단순한 도형의 윤곽을 채워보세요. 정답은 하나가 아니에요!"
)

game_html = r"""
<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Jua&display=swap');
  * { box-sizing: border-box; }
  body { margin: 0; color: #514957; background: transparent; font-family: 'Jua', 'Malgun Gothic', sans-serif; }
  .game { padding: 18px; border: 1px solid #f0e5ec; border-radius: 26px; background: #fffdfc; box-shadow: 0 12px 35px #76617a12; }
  .toolbar { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin-bottom: 14px; }
  .puzzle-picker, .actions { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; }
  .label { margin-right: 3px; color: #887b8d; font-size: 13px; font-weight: 700; }
  button, select { min-height: 40px; padding: 0 15px; border: 1px solid #eee3ed; border-radius: 16px; color: #5c5360; background: #fff; font: inherit; font-size: 13px; cursor: pointer; transition: .15s ease; }
  button:hover, select:hover { border-color: #d7c7dc; background: #fcf8ff; }
  button:focus-visible, select:focus-visible { outline: 3px solid #c8b4e588; outline-offset: 2px; }
  button.primary { color: #fff; background: #78ad9d; border-color: #78ad9d; }
  button.primary:hover { background: #659987; }
  button.answer-button { color: #77613a; background: #fff4d4; border-color: #efdfa9; }
  button.answer-button:hover { background: #ffefc2; }
  button:disabled { opacity: .42; cursor: default; }
  .choice.active { color: #644f58; background: #f8d5c6; border-color: #f2c4b2; }
  .board-wrap { position: relative; overflow: hidden; border-radius: 22px; background: #fff9e9; }
  svg { display: block; width: 100%; height: auto; touch-action: none; user-select: none; }
  .board-grid { fill: url(#grid); }
  .target { fill: #dcd3eb; fill-opacity: .58; stroke: #a998bb; stroke-width: 2.5; stroke-dasharray: 8 7; stroke-linejoin: round; }
  .target-label { fill: #8a857a; font-size: 15px; font-weight: 700; letter-spacing: 1px; }
  .piece { cursor: grab; stroke: #ffffffd9; stroke-width: 3; stroke-linejoin: round; filter: drop-shadow(0 3px 2px #685a701a); }
  .answer-preview .piece { transition: transform 650ms cubic-bezier(.2,.8,.2,1); }
  .piece:active { cursor: grabbing; }
  .piece.selected { stroke: #715e7e; stroke-width: 4; filter: drop-shadow(0 4px 4px #685a7033); }
  .piece-name { fill: #514957; font-size: 13px; font-weight: 700; text-anchor: middle; dominant-baseline: central; pointer-events: none; }
  .zone-label { fill: #9a8da2; font-size: 13px; font-weight: 700; letter-spacing: 1.5px; }
  .status { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 13px 3px 0; color: #817687; font-size: 13px; }
  .status strong { color: #659987; }
  .hint { margin-top: 13px; padding: 13px 16px; border-radius: 18px; color: #6d6272; background: #fff7df; font-size: 13px; line-height: 1.7; }
  kbd { display: inline-block; padding: 1px 7px; border: 1px solid #e8ddeb; border-radius: 8px; color: #665a70; background: #fff; font: inherit; font-size: 11px; }
  @media (max-width: 620px) {
    .game { padding: 12px; border-radius: 20px; }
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
    <div class="puzzle-picker" role="group" aria-label="도형 고르기">
      <span class="label">도형 고르기</span>
      <button class="choice active" data-puzzle="triangle" aria-pressed="true">삼각형</button>
      <button class="choice" data-puzzle="square" aria-pressed="false">정사각형</button>
      <button class="choice" data-puzzle="diamond" aria-pressed="false">마름모</button>
      <button class="choice" data-puzzle="hexagon" aria-pressed="false">육각형</button>
    </div>
    <div class="actions">
      <button id="rotate" title="선택한 조각을 45도 회전 (R)">↻ 회전</button>
      <button id="flip" title="선택한 조각 뒤집기 (F)">⇄ 뒤집기</button>
      <button id="answer" class="answer-button" aria-pressed="false">✨ 정답 보기</button>
      <button id="reset" class="primary">다시 시작</button>
    </div>
  </div>
  <div class="board-wrap">
    <svg id="board" viewBox="0 0 1000 570" role="application" aria-label="칠교놀이 보드. 조각을 드래그해서 옮겨보세요.">
      <defs>
        <pattern id="grid" width="30" height="30" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="1" fill="#eadfbd"/>
        </pattern>
      </defs>
      <rect width="1000" height="570" class="board-grid"/>
      <text x="255" y="58" text-anchor="middle" class="zone-label">도형을 완성해 보세요</text>
      <text x="745" y="58" text-anchor="middle" class="zone-label">칠교 조각 7개</text>
      <g id="target"></g>
      <g id="pieces"></g>
    </svg>
  </div>
  <div class="status">
    <span id="selection">조각을 눌러 선택한 뒤 드래그해 보세요.</span>
    <span><strong id="used-count">0</strong> / 7 조각을 도형 쪽으로 옮겼어요</span>
  </div>
  <div class="hint">
    <strong>놀이 방법</strong> 조각을 드래그해 도형 안에 놓아보세요. 선택한 조각은 <kbd>회전</kbd> 버튼이나
    <kbd>R</kbd> 키로 돌리고, <kbd>뒤집기</kbd> 버튼이나 <kbd>F</kbd> 키로 뒤집을 수 있어요.
    <kbd>정답 보기</kbd>를 누르면 한 가지 예시 배치를 볼 수 있어요.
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
  const answerButton = document.getElementById('answer');
  const puzzles = {
    triangle: { name: '삼각형', path: 'M 255 145 L 405 405 L 105 405 Z' },
    square: { name: '정사각형', path: 'M 125 155 L 385 155 L 385 415 L 125 415 Z' },
    diamond: { name: '마름모', path: 'M 255 135 L 405 285 L 255 435 L 105 285 Z' },
    hexagon: { name: '육각형', path: 'M 165 165 L 345 165 L 435 285 L 345 405 L 165 405 L 75 285 Z' }
  };
  const shapes = [
    { name: '큰 삼각형', points: '0,0 132,0 0,132', width: 132, height: 132, color: '#f3a681' },
    { name: '큰 삼각형', points: '0,0 132,0 0,132', width: 132, height: 132, color: '#f1cc7d' },
    { name: '중간 삼각형', points: '0,0 93,0 0,93', width: 93, height: 93, color: '#91c5b0' },
    { name: '작은 삼각형', points: '0,0 66,0 0,66', width: 66, height: 66, color: '#9eb6df' },
    { name: '작은 삼각형', points: '0,0 66,0 0,66', width: 66, height: 66, color: '#b99bd0' },
    { name: '정사각형', points: '0,0 66,0 66,66 0,66', width: 66, height: 66, color: '#e99aa5' },
    { name: '평행사변형', points: '0,0 66,0 132,66 66,66', width: 132, height: 66, color: '#8ec6d4' }
  ];
  const startPositions = [
    [555, 112], [715, 126], [570, 285], [720, 287],
    [565, 418], [700, 410], [825, 285]
  ];
  const answerLayouts = {
    triangle: [[170, 170, 0], [250, 170, 90], [150, 275, 0], [243, 275, 0], [290, 275, 90], [205, 345, 0], [145, 345, 0]],
    square: [[135, 155, 0], [267, 155, 90], [135, 287, 0], [228, 287, 0], [294, 287, 90], [228, 353, 0], [135, 353, 0]],
    diamond: [[150, 175, 45], [255, 175, 135], [145, 280, 45], [238, 280, 0], [284, 280, 90], [205, 346, 0], [145, 346, 45]],
    hexagon: [[135, 175, 0], [267, 175, 90], [135, 285, 0], [228, 285, 0], [294, 285, 90], [228, 351, 0], [135, 351, 0]]
  };
  let selected = null;
  let activePuzzle = 'triangle';
  let drag = null;
  let pieces = [];
  let answerShown = false;
  let answerSnapshot = null;
  let answerTransitionTimer = null;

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
        if (answerShown) return;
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
    if (answerShown && piece) return;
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
    if (event.button !== 0 || answerShown) return;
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
    selectionLabel.textContent = answerShown
      ? `${puzzles[activePuzzle].name} 정답 예시를 보여주고 있어요.`
      : selected ? `${selected.name} 조각을 선택했어요 · ${selected.rotation}°` : '조각을 눌러 선택한 뒤 드래그해 보세요.';
    const count = pieces.filter(piece => piece.x < 490).length;
    usedCount.textContent = String(count);
  }

  function setAnswerShown(isShown) {
    answerShown = isShown;
    answerButton.textContent = isShown ? '예시 닫기' : '✨ 정답 보기';
    answerButton.setAttribute('aria-pressed', String(isShown));
  }

  function hideAnswer() {
    if (!answerShown || !answerSnapshot) return;
    setAnswerShown(false);
    pieces.forEach((piece, index) => {
      Object.assign(piece, answerSnapshot[index]);
      renderPiece(piece);
    });
    answerSnapshot = null;
    clearTimeout(answerTransitionTimer);
    answerTransitionTimer = setTimeout(() => svg.classList.remove('answer-preview'), 1200);
    updateStatus();
  }

  function showAnswer() {
    answerSnapshot = pieces.map(({ x, y, rotation, flipped }) => ({ x, y, rotation, flipped }));
    setAnswerShown(true);
    selectPiece(null);
    clearTimeout(answerTransitionTimer);
    svg.classList.add('answer-preview');
    svg.getBoundingClientRect();
    answerLayouts[activePuzzle].forEach(([x, y, rotation], index) => {
      Object.assign(pieces[index], { x, y, rotation, flipped: false });
      renderPiece(pieces[index]);
    });
    updateStatus();
  }

  function drawTarget() {
    targetLayer.replaceChildren();
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('d', puzzles[activePuzzle].path);
    path.setAttribute('class', 'target');
    targetLayer.appendChild(path);
  }

  function reset() {
    setAnswerShown(false);
    answerSnapshot = null;
    clearTimeout(answerTransitionTimer);
    svg.classList.remove('answer-preview');
    activePuzzle = document.querySelector('.choice.active')?.dataset.puzzle || 'triangle';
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
  answerButton.addEventListener('click', () => {
    if (answerShown) hideAnswer();
    else showAnswer();
  });
  document.getElementById('reset').addEventListener('click', reset);
  document.querySelectorAll('.choice').forEach(button => button.addEventListener('click', () => {
    hideAnswer();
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
