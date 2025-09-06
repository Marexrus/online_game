
def update_count(id, cursor,connect, tp,win):

    if win:
        cursor.execute("select win from stats where id = ?", [id])
        data = cursor.fetchone()

        d1 = data[0] + 1

        cursor.execute("update stats set win = ? where id=?", [d1, id])
    else:
        cursor.execute("select lose from stats where id = ?", [id])
        data = cursor.fetchone()

        d1 = data[0] + 1

        cursor.execute("update stats set lose = ? where id=?", [d1, id])

    if tp == 'rock':
        cursor.execute("select rock_count, game_count from stats where id = ?",[id])
    elif tp == 'paper':
        cursor.execute("select paper_count, game_count from stats where id = ?",[id])
    elif tp == 'scissors':
        cursor.execute("select scissors_count, game_count from stats where id = ?",[id])

    data=cursor.fetchone()
    print(data)

    d1 = data[0]+1
    d2 = data[1] + 1

    if tp == 'rock':
        cursor.execute("update stats set rock_count = ?, game_count = ? where id=?", [d1,d2,id])
    elif tp == 'paper':
        cursor.execute("update stats set paper_count = ?, game_count = ? where id=?", [d1,d2,id])
    elif tp == 'scissors':
        cursor.execute("update stats set scissors_count = ?, game_count = ? where id=?", [d1,d2,id])

    connect.commit()

def update_date(cursor,connect,id,date):
    cursor.execute("update stats set last_game = ? where id=?", [date,id])
    connect.commit()
