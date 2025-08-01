import eventlet
eventlet.monkey_patch()

from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import eventlet

eventlet.monkey_patch()

import random  
import math


app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app, cors_allowed_origins="*")

# State shared between clients
obstacle1x = random.uniform(50, 500)
obstacle1y = random.uniform(100, 300)
obstacle2x = random.uniform(50, 500)
obstacle2y = random.uniform(100, 300)
state = {
    'paddles': {
        'player1': {'x': 20, 'y': 150},
        'player2': {'x': 570, 'y': 150}
    },
    'ball': {'x': 300, 'y': 200, 'vx': 25, 'vy': 25},
    'obstacles':  {
        'obstacle1': {'x': obstacle1x, 'y': 0},
        'obstacle2': {'x': obstacle2x, 'y': obstacle2y}
    },
}

@socketio.on('connect')
def on_connect():
    emit('state_update', state)

@socketio.on('paddle_move')
def handle_paddle_move(data):
    state['paddles'][data['player']] = {'x': data['x'], 'y': data['y']}
    emit('state_update', state, broadcast=True)

obstacle_size=100

def game_loop():
    import random
    while True:
        ball = state['ball']
        ball['x'] += ball['vx']
        ball['y'] += ball['vy']

        # Bounce off top/bottom
        if ball['y'] <= 0 or ball['y'] >= 400:
            ball['vy'] *= -1
            ball['vy'] = 0.8 * ball['vy']
            ball['vx'] = 1.2 * ball['vx']

        # Get paddles
        p1 = state['paddles']['player1']
        p2 = state['paddles']['player2']
        ball_radius = 10

        # Get obstacles
        o1 = state['obstacles']['obstacle1']
        o2 = state['obstacles']['obstacle2']

        # Collision with player1 paddle
        if (
            ball['x'] - ball_radius <= p1['x'] + 10 and
            p1['y'] <= ball['y'] <= p1['y'] + 60
        ):
            ball['vx'] = abs(ball['vx'])
            ball['vy'] += random.choice([-1, 0, 1])

        # Collision with player2 paddle
        if (
            ball['x'] + ball_radius >= p2['x'] and
            p2['y'] <= ball['y'] <= p2['y'] + 60
        ):
            ball['vx'] = -abs(ball['vx'])
            ball['vy'] += random.choice([-1, 0, 1])

        if ball_hits_rect(ball, o1, ball_radius):
            if ball['x'] < o1['x'] or ball['x'] > o1['x'] + obstacle_size:
                ball['vx'] *= -1
            else:
                ball['vy'] *= -1

        if ball_hits_rect(ball, o2, ball_radius):
            if ball['x'] < o2['x'] or ball['x'] > o2['x'] + obstacle_size:
                ball['vx'] *= -1
            else:
                ball['vy'] *= -1


        # Goal detection
        if ball['x'] <= 0 or ball['x'] >= 600:
            ball['x'], ball['y'] = 300, 200
            angle = random.uniform(0, 2 * math.pi)
            speed = 60
            ball['vx'] = speed * math.cos(angle)
            ball['vy'] = speed * math.sin(angle)

        socketio.emit('state_update', state)
        socketio.sleep(0.03)

def ball_hits_rect(ball, rect, radius):
    ball_left = ball['x'] - radius
    ball_right = ball['x'] + radius
    ball_top = ball['y'] - radius
    ball_bottom = ball['y'] + radius

    rect_left = rect['x']
    rect_right = rect['x'] + obstacle_size
    rect_top = rect['y']
    rect_bottom = rect['y'] + obstacle_size

    return not (
        ball_right < rect_left or
        ball_left > rect_right or
        ball_bottom < rect_top or
        ball_top > rect_bottom
    )


@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    socketio.start_background_task(game_loop)
    socketio.run(app, host='0.0.0.0', port=5050)

