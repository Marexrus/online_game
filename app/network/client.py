import socket
import asyncio
from threading import Thread
import time
from ast import literal_eval
import datetime

import globals as gl
import database.responses as responses

# response view
# type_response/self_addres/argument/


class Client:
    def __init__(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.client.bind(('localhost', 0))
        self.addr=self.client.getsockname()
        self.loop = asyncio.new_event_loop()
        self.running = False

        self.server_addr = ('localhost', 56565)

    def start(self):
        """Запускает фоновый асинхронный обработчик"""
        self.running = True
        Thread(target=self._run_async_loop, daemon=True).start()
        Thread(target=self.heartbeat, daemon=True).start()

    def _run_async_loop(self):
        """Запускает asyncio loop в отдельном потоке"""
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self._listen_server())

    def send(self, message: str):
        """Синхронная отправка сообщения"""
        self.client.sendto(message.encode('utf-8'), self.server_addr)

    def stop(self):
        """Остановка клиента"""
        self.running = False
        self.client.close()

    def heartbeat(self):
        while True:
            self.client.sendto(f'heartbeat/{self.addr}'.encode('utf-8'), self.server_addr)
            time.sleep(1)

    def update_stats(self):
        current_datetime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        responses.update_date(gl.database['cursor'], gl.database['connect'], gl.user_data['id'], current_datetime)
        if self.addr == gl.winner_addr:
            responses.update_count(gl.user_data['id'], gl.database['cursor'], gl.database['connect'], gl.winner_choice,
                                   True)
        else:
            responses.update_count(gl.user_data['id'], gl.database['cursor'], gl.database['connect'], gl.winner_choice,
                                   False)


    async def _listen_server(self):
        """Асинхронно слушает сообщения"""
        while self.running:
            try:
                data, addr = await self.loop.run_in_executor(None, self.client.recvfrom, 1024)
                data = data.decode('utf-8')
                words=data.split('/')
                if words[0] != 'heartbeat':
                    print(f"{data}-----{addr}")
                    if words[0] == 'success':
                        if words[1] == 'start_round':
                            gl.game_state = 'start_round'
                        elif words[1] == 'end_round':
                            gl.game_state = 'start_pause'
                        elif words[1] == 'join':
                            gl.game_state = 'in_room'
                    elif words[0] == 'error':
                        if words[1] == 'room_fill':
                            await asyncio.sleep(1)
                            gl.game_state = 'reconnect_room'

                    elif words[0] == 'winner':
                        if words[1] != "None":
                            gl.winner_name = words[1]
                            gl.winner_addr = literal_eval(words[2])
                            gl.winner_choice = words[3]

                            self.update_stats()
                        else:
                            gl.winner_choice = words[1]
            except Exception as e:
                print(f"Receive error: {e}")
                break
