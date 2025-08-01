const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");

let socket = io();
let player = prompt("Enter player1 or player2");
let state = {
    paddles: {player1: 150, player2: 150},
    ball: {x: 300, y: 200},
    obstacles: {obstacle1: {x: 100, y: 200}, obstacle1: {x: 300, y: 200}},
};

document.addEventListener('keydown', e => {
    const paddle = state.paddles[player];
    if (!paddle) return;

    let dx = 0, dy = 0;
    if (e.key === 'w') dy = -10;
    if (e.key === 's') dy = 10;
    if (e.key === 'a') dx = -10;
    if (e.key === 'd') dx = 10;

    if (dx !== 0 || dy !== 0) {
        paddle.x += dx;
        paddle.y += dy;
        socket.emit('paddle_move', {player, x: paddle.x, y: paddle.y});
    }
});

socket.on('state_update', data => {
    state = data;
    draw();
});

function draw() {
    ctx.clearRect(0, 0, 600, 400);
    ctx.fillStyle = 'white';

    const p1 = state.paddles.player1;
    const p2 = state.paddles.player2;

    if (p1) ctx.fillRect(p1.x, p1.y, 10, 60);
    if (p2) ctx.fillRect(p2.x, p2.y, 10, 60);

    ctx.beginPath();
    ctx.arc(state.ball.x, state.ball.y, 10, 0, Math.PI * 2);
    ctx.fill();

    o_size = 100;
    ctx.fillRect(state.obstacles.obstacle1.x, state.obstacles.obstacle1.y, o_size, o_size);
    ctx.fillRect(state.obstacles.obstacle2.x, state.obstacles.obstacle2.y, o_size, o_size);
}
