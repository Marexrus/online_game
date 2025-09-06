
def connection(self):
    self.client = cl.Client()
    self.client.start()

def register(self ,addr):
    name ='admin'
    self.client.send(f'register/{addr}/{name}')

def join_room(self ,addr, room):
    self.client.send(f'join/{addr}/{room}')