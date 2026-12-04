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
  #details { pointer-events: none; }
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
    <div class="puzzle-picker" role="group" aria-label="칠교 그림 고르기">
      <span class="label">오늘의 칠교놀이</span>
      <button class="choice active" data-puzzle="square" aria-pressed="true">정사각형 채우기</button>
      <button class="choice" data-puzzle="squirrel" aria-pressed="false">🐿️ 다람쥐</button>
      <button class="choice" data-puzzle="fox" aria-pressed="false">🦊 여우</button>
    </div>
    <div class="actions">
      <button id="rotate" title="선택한 조각을 45도 회전 (R)">↻ 회전</button>
      <button id="flip" title="선택한 조각 뒤집기 (F)">⇄ 뒤집기</button>
      <button id="answer" class="answer-button" aria-pressed="false" disabled>🔒 정답 보기 (0/7)</button>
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
      <text x="255" y="58" text-anchor="middle" class="zone-label">모양을 완성해 보세요</text>
      <text x="745" y="58" text-anchor="middle" class="zone-label">칠교 조각 7개</text>
      <g id="target"></g>
      <g id="pieces"></g>
      <g id="details" aria-hidden="true"></g>
    </svg>
  </div>
  <div class="status">
    <span id="selection" aria-live="polite">조각을 눌러 선택한 뒤 드래그해 보세요.</span>
    <span><strong id="used-count">0</strong> / 7 조각을 모양 안에 놓았어요</span>
  </div>
  <div class="hint">
    <strong>놀이 방법</strong> 일곱 조각을 정사각형 안에 빈틈없이 채워보세요. 선택한 조각은 <kbd>회전</kbd> 버튼이나
    <kbd>R</kbd> 키로 돌리고, <kbd>뒤집기</kbd> 버튼이나 <kbd>F</kbd> 키로 뒤집을 수 있어요.
    조각을 하나씩 움직이면 <kbd>정답 보기</kbd>가 열려요.
  </div>
</main>
<script>
(() => {
  const svg = document.getElementById('board');
  const piecesLayer = document.getElementById('pieces');
  const targetLayer = document.getElementById('target');
  const detailsLayer = document.getElementById('details');
  const selectionLabel = document.getElementById('selection');
  const usedCount = document.getElementById('used-count');
  const rotateButton = document.getElementById('rotate');
  const flipButton = document.getElementById('flip');
  const answerButton = document.getElementById('answer');
  const largeSide = 132;
  const mediumSide = largeSide / Math.SQRT2;
  const smallSide = 66;
  const unit = largeSide / (2 * Math.SQRT2);
  const puzzles = {
    square: {
      name: '정사각형',
      area: 16,
      outline: [[0, 0], [4, 0], [4, 4], [0, 4]],
      layout: [
        [2, 2, 45], [2, 2, 135], [4, 0, 90],
        [1, 1, 225], [2, 2, 315], [2, 0, 45], [3, 1, 45]
      ]
    },
    squirrel: {
      name: '다람쥐',
      area: 16,
      outline: [
        [1, 1.82843], [2, 2.82843], [2, 4.82843], [2.41421, 4.41421],
        [2.41421, 3], [4.41421, 1], [4.41421, 0], [6.41421, 2],
        [4.41421, 2], [4.41421, 3], [5.41421, 4], [4.41421, 5],
        [5.24264, 5.82843], [1, 5.82843], [1, 3.82843], [0, 2.82843]
      ],
      layout: [
        [2.414211, 5.828429, 270], [2.414217, 3, 315], [4.414213, 1.999997, 270],
        [2.414215, 5.828425, 180], [5.414217, 4, 135], [1, 1.82843, 45],
        [3, 3.82843, 135, true]
      ]
    },
    fox: {
      name: '여우',
      area: 16,
      outlines: [
        [
          [8.39949, 0], [6.89949, 1.5], [6.89949, 6.32843], [4.89949, 4.32843],
          [4.07107, 4.32843], [3.82843, 4.57107], [3.82843, 6.57107],
          [2.82843, 5.57107], [2.82843, 2.74264], [5.65685, 2.74264],
          [6.39949, 2], [5.39949, 1], [6.39949, 0]
        ],
        [[1.41421, 4.74264], [0, 4.74264], [1.41421, 3.32843], [2.82843, 3.32843]]
      ],
      layout: [
        [6.899499, 4.328429, 180], [2.828431, 2.742641, 0], [6.899497, 4.328423, 90],
        [7.39949, 0.999997, 225], [2.828423, 5.57107, 315], [6.39949, 0, 45],
        [-0.000004, 3.328423, 0, true]
      ]
    }
  };
  const shapes = [
    { name: '큰 삼각형', points: `0,0 ${largeSide},0 0,${largeSide}`, width: largeSide, height: largeSide, color: '#f3a681' },
    { name: '큰 삼각형', points: `0,0 ${largeSide},0 0,${largeSide}`, width: largeSide, height: largeSide, color: '#f1cc7d' },
    { name: '중간 삼각형', points: `0,0 ${mediumSide},0 0,${mediumSide}`, width: mediumSide, height: mediumSide, color: '#91c5b0' },
    { name: '작은 삼각형', points: `0,0 ${smallSide},0 0,${smallSide}`, width: smallSide, height: smallSide, color: '#9eb6df' },
    { name: '작은 삼각형', points: `0,0 ${smallSide},0 0,${smallSide}`, width: smallSide, height: smallSide, color: '#b99bd0' },
    { name: '정사각형', points: `0,0 ${smallSide},0 ${smallSide},${smallSide} 0,${smallSide}`, width: smallSide, height: smallSide, color: '#e99aa5' },
    { name: '평행사변형', points: `0,0 ${smallSide},0 ${smallSide * 2},${smallSide} ${smallSide},${smallSide}`, width: smallSide * 2, height: smallSide, color: '#8ec6d4' }
  ];
  const startPositions = [
    [555, 112], [715, 126], [570, 285], [720, 287],
    [565, 418], [700, 410], [825, 285]
  ];
  let selected = null;
  let activePuzzle = 'square';
  let target = null;
  let drag = null;
  let pieces = [];
  let answerShown = false;
  let answerSnapshot = null;
  let answerTransitionTimer = null;
  const movedPieces = new Set();

  function createPieces() {
    piecesLayer.replaceChildren();
    selected = null;
    movedPieces.clear();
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
      const piece = { ...shape, group, polygon, x: startPositions[index][0], y: startPositions[index][1], rotation: 0, flipped: false, index };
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
    drag = { piece, dx: point.x - piece.x, dy: point.y - piece.y, startX: piece.x, startY: piece.y };
    piece.group.setPointerCapture(event.pointerId);
  }

  function movePiece(event) {
    if (!drag) return;
    const point = pointFromEvent(event);
    drag.piece.x = Math.max(12, Math.min(988 - drag.piece.width, point.x - drag.dx));
    drag.piece.y = Math.max(75, Math.min(558 - drag.piece.height, point.y - drag.dy));
    recordPieceMove(drag.piece, drag.startX, drag.startY);
    renderPiece(drag.piece);
    updateStatus();
  }

  function recordPieceMove(piece, startX, startY) {
    if (Math.hypot(piece.x - startX, piece.y - startY) >= 8) {
      movedPieces.add(piece.index);
    }
  }

  function endDrag() { drag = null; }

  function configureTarget() {
    const puzzle = puzzles[activePuzzle];
    const outlines = puzzle.outlines || [puzzle.outline];
    const points = outlines.flat();
    const xs = points.map(([x]) => x);
    const ys = points.map(([, y]) => y);
    const centerX = (Math.min(...xs) + Math.max(...xs)) / 2;
    const centerY = (Math.min(...ys) + Math.max(...ys)) / 2;
    target = {
      x: 255 - centerX * unit,
      y: 285 - centerY * unit,
      area: puzzle.area * unit * unit,
      outlines: outlines.map(outline => outline.map(([x, y]) => ({
        x: 255 + (x - centerX) * unit,
        y: 285 + (y - centerY) * unit
      })))
    };
  }

  function piecePoints(piece) {
    const centerX = piece.width / 2;
    const centerY = piece.height / 2;
    const radians = piece.rotation * Math.PI / 180;
    const cos = Math.cos(radians);
    const sin = Math.sin(radians);
    return Array.from(piece.polygon.points, point => {
      const x = piece.flipped ? piece.width - point.x : point.x;
      const dx = x - centerX;
      const dy = point.y - centerY;
      return {
        x: piece.x + centerX + dx * cos - dy * sin,
        y: piece.y + centerY + dx * sin + dy * cos
      };
    });
  }

  function polygonArea(points) {
    return Math.abs(points.reduce((sum, point, index) => {
      const next = points[(index + 1) % points.length];
      return sum + point.x * next.y - next.x * point.y;
    }, 0)) / 2;
  }

  function polygonIntersection(subject, clipper) {
    let output = subject;
    const direction = Math.sign(clipper.reduce((sum, point, index) => {
      const next = clipper[(index + 1) % clipper.length];
      return sum + point.x * next.y - next.x * point.y;
    }, 0)) || 1;
    for (let index = 0; index < clipper.length; index += 1) {
      const start = clipper[index];
      const end = clipper[(index + 1) % clipper.length];
      const input = output;
      output = [];
      if (!input.length) break;
      const side = point => direction * ((end.x - start.x) * (point.y - start.y) - (end.y - start.y) * (point.x - start.x));
      for (let pointIndex = 0; pointIndex < input.length; pointIndex += 1) {
        const current = input[pointIndex];
        const next = input[(pointIndex + 1) % input.length];
        const currentSide = side(current);
        const nextSide = side(next);
        if (currentSide >= -1e-7 && nextSide >= -1e-7) {
          output.push(next);
        } else if (currentSide >= -1e-7 && nextSide < -1e-7) {
          const ratio = currentSide / (currentSide - nextSide);
          output.push({
            x: current.x + ratio * (next.x - current.x),
            y: current.y + ratio * (next.y - current.y)
          });
        } else if (currentSide < -1e-7 && nextSide >= -1e-7) {
          const ratio = currentSide / (currentSide - nextSide);
          output.push({
            x: current.x + ratio * (next.x - current.x),
            y: current.y + ratio * (next.y - current.y)
          }, next);
        }
      }
    }
    return output;
  }

  function pointInTarget(point, tolerance = 0) {
    for (const outline of target.outlines) {
      let inside = false;
      for (let index = 0; index < outline.length; index += 1) {
        const start = outline[index];
        const end = outline[(index + 1) % outline.length];
        const dx = end.x - start.x;
        const dy = end.y - start.y;
        const lengthSquared = dx * dx + dy * dy;
        const projection = Math.max(0, Math.min(1,
          ((point.x - start.x) * dx + (point.y - start.y) * dy) / lengthSquared
        ));
        const distance = Math.hypot(
          point.x - (start.x + projection * dx),
          point.y - (start.y + projection * dy)
        );
        if (distance <= tolerance) return true;
        if ((start.y > point.y) !== (end.y > point.y) &&
            point.x < start.x + (point.y - start.y) * dx / dy) {
          inside = !inside;
        }
      }
      if (inside) return true;
    }
    return false;
  }

  function segmentsCross(firstStart, firstEnd, secondStart, secondEnd) {
    const cross = (start, end, point) =>
      (end.x - start.x) * (point.y - start.y) - (end.y - start.y) * (point.x - start.x);
    const firstLength = Math.hypot(firstEnd.x - firstStart.x, firstEnd.y - firstStart.y);
    const secondLength = Math.hypot(secondEnd.x - secondStart.x, secondEnd.y - secondStart.y);
    const firstA = cross(firstStart, firstEnd, secondStart) / firstLength;
    const firstB = cross(firstStart, firstEnd, secondEnd) / firstLength;
    const secondA = cross(secondStart, secondEnd, firstStart) / secondLength;
    const secondB = cross(secondStart, secondEnd, firstEnd) / secondLength;
    return firstA * firstB < 0 && secondA * secondB < 0 &&
      Math.min(Math.abs(firstA), Math.abs(firstB), Math.abs(secondA), Math.abs(secondB)) > 0.1;
  }

  function polygonFitsTarget(points) {
    if (points.some(point => !pointInTarget(point, 2))) return false;
    for (let index = 0; index < points.length; index += 1) {
      const start = points[index];
      const end = points[(index + 1) % points.length];
      const midpoint = { x: (start.x + end.x) / 2, y: (start.y + end.y) / 2 };
      if (!pointInTarget(midpoint, 2)) return false;
      for (const outline of target.outlines) {
        for (let targetIndex = 0; targetIndex < outline.length; targetIndex += 1) {
          if (segmentsCross(
            start, end,
            outline[targetIndex],
            outline[(targetIndex + 1) % outline.length]
          )) return false;
        }
      }
    }
    return true;
  }

  function isSolved(polygons) {
    if (polygons.some(points => !polygonFitsTarget(points))) return false;
    const piecesArea = polygons.reduce((sum, points) => sum + polygonArea(points), 0);
    if (Math.abs(piecesArea - target.area) > 0.1) return false;

    for (let first = 0; first < polygons.length; first += 1) {
      for (let second = first + 1; second < polygons.length; second += 1) {
        if (polygonArea(polygonIntersection(polygons[first], polygons[second])) > 4) return false;
      }
    }
    return true;
  }

  function updateStatus() {
    const polygons = pieces.map(piecePoints);
    const count = polygons.filter(points => points.every(point => pointInTarget(point, 2))).length;
    const solved = pieces.length === 7 && isSolved(polygons);
    drawAnimalDetails(answerShown || solved);
    selectionLabel.textContent = answerShown
      ? '정답 예시를 보여주고 있어요.'
      : solved ? `${puzzles[activePuzzle].name} 모양을 완성했어요! 🎉`
      : selected ? `${selected.name} 조각을 선택했어요 · ${selected.rotation}°`
      : '조각을 선택한 모양 안에 빈틈없이 채워보세요.';
    usedCount.textContent = String(count);
    updateAnswerButton();
  }

  function drawAnimalDetails(visible) {
    detailsLayer.replaceChildren();
    const face = {
      squirrel: { eye: [5.2, 1.1], nose: [6.15, 1.85], tail: true },
      fox: { eye: [7.2, 0.9], nose: [8.15, 0.2] }
    }[activePuzzle];
    if (!visible || !face) return;

    const point = ([x, y]) => [target.x + x * unit, target.y + y * unit];
    const addCircle = (coordinates, radius, fill) => {
      const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      const [x, y] = point(coordinates);
      circle.setAttribute('cx', String(x));
      circle.setAttribute('cy', String(y));
      circle.setAttribute('r', String(radius));
      circle.setAttribute('fill', fill);
      detailsLayer.appendChild(circle);
    };

    addCircle(face.eye, 4.5, '#51443f');
    addCircle([face.eye[0] - 0.04, face.eye[1] - 0.04], 1.2, '#fff9e9');
    addCircle(face.nose, 3.2, '#51443f');

    if (face.tail) {
      const tail = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      const [x, y] = point([0.6, 3.35]);
      tail.setAttribute('d', `M ${x} ${y} C ${x + 24} ${y - 28}, ${x + 58} ${y - 19}, ${x + 61} ${y + 3} C ${x + 64} ${y + 28}, ${x + 27} ${y + 34}, ${x + 22} ${y + 9}`);
      tail.setAttribute('fill', 'none');
      tail.setAttribute('stroke', '#a16f45');
      tail.setAttribute('stroke-width', '3');
      tail.setAttribute('stroke-linecap', 'round');
      detailsLayer.appendChild(tail);
    }
  }

  function updateAnswerButton() {
    const unlocked = pieces.length === 7 && movedPieces.size === 7;
    answerButton.disabled = !answerShown && !unlocked;
    answerButton.textContent = answerShown
      ? '예시 닫기'
      : unlocked ? '✨ 정답 보기' : `🔒 정답 보기 (${movedPieces.size}/7)`;
    answerButton.setAttribute('aria-pressed', String(answerShown));
  }

  function setAnswerShown(isShown) {
    answerShown = isShown;
    updateAnswerButton();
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
    puzzles[activePuzzle].layout.forEach(([gridX, gridY, rotation, flipped = false], index) => {
      const piece = pieces[index];
      const radians = rotation * Math.PI / 180;
      const centerX = piece.width / 2;
      const centerY = piece.height / 2;
      const rotatedCenterX = centerX * Math.cos(radians) - centerY * Math.sin(radians);
      const rotatedCenterY = centerX * Math.sin(radians) + centerY * Math.cos(radians);
      Object.assign(piece, {
        x: target.x + gridX * unit - centerX + rotatedCenterX,
        y: target.y + gridY * unit - centerY + rotatedCenterY,
        rotation,
        flipped
      });
      renderPiece(piece);
    });
    updateStatus();
  }

  function drawTarget() {
    targetLayer.replaceChildren();
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    const pathData = target.outlines.map(outline =>
      outline.map((point, index) => `${index === 0 ? 'M' : 'L'} ${point.x} ${point.y}`).join(' ') + ' Z'
    ).join(' ');
    path.setAttribute('d', pathData);
    path.setAttribute('class', 'target');
    path.setAttribute('fill-rule', 'evenodd');
    targetLayer.appendChild(path);
  }

  function reset() {
    setAnswerShown(false);
    answerSnapshot = null;
    clearTimeout(answerTransitionTimer);
    svg.classList.remove('answer-preview');
    activePuzzle = document.querySelector('.choice.active')?.dataset.puzzle || 'square';
    configureTarget();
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
    updateStatus();
  });
  answerButton.addEventListener('click', () => {
    if (answerShown) hideAnswer();
    else if (movedPieces.size === 7) showAnswer();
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
    reset();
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
      const startX = selected.x;
      const startY = selected.y;
      selected.x = Math.max(12, Math.min(988 - selected.width, selected.x + moves[event.key][0]));
      selected.y = Math.max(75, Math.min(558 - selected.height, selected.y + moves[event.key][1]));
      recordPieceMove(selected, startX, startY);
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
