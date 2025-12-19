import asyncio

import tornado.ioloop
import tornado.web
import tornado.escape
import bcrypt
from db import DatabaseConf
from pymongo import AsyncMongoClient


COOKIE_SECRET = "ron"

client = AsyncMongoClient("mongodb://localhost:27017")
db = client["messages_db"]
db_interface = DatabaseConf(db)


class BaseHandler(tornado.web.RequestHandler):

    def GetUser(self):
        bLog = self.get_secure_cookie("user")
        if not bLog:
            return None
        return tornado.escape.json_decode(bLog)

    def write_json(self, data, status=200):
        self.set_status(status)
        self.set_header("Content-Type", "application/json")
        self.finish(tornado.escape.json_encode(data))

    def require_auth(self):
        user = self.GetUser()
        if not user:
            self.write_json({"error": "Non autenticato"}, 401)
            return None
        return user


class AuthHandler(BaseHandler):
    async def get(self, action):
        if action in ["register", "login"]:
            self.redirect(f"/static/{action}.html")
        else:
            self.write_json({"error": "Not found"}, 404)


    async def post(self, action):
        body = tornado.escape.json_decode(self.request.body or b"{}")
        email = body.get("email", "").strip()
        password = body.get("password", "")

        if action == "register":
            if not email or not password:
                return self.write_json({"error": "Email e password obbligatorie"}, 400)

            if await db_interface.GetUserByEmail(email):
                return self.write_json({"error": "Utente già registrato"}, 400)

            hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
            await db_interface.SetUser(email, hashed)
            return self.write_json({"message": "Registrazione completata"}, 201)

        if action == "login":
            user = await db_interface.GetUserByEmail(email)
            if not user or not bcrypt.checkpw(password.encode(), user["password"]):
                return self.write_json({"error": "Credenziali errate"}, 401)

            user_data = {
                "id": str(user["_id"]),
                "email": user["email"]
            }

            self.set_secure_cookie("user", tornado.escape.json_encode(user_data))
            return self.write_json({"message": "Login effettuato", "user": user_data})

        if action == "logout":
            self.clear_cookie("user")
            return self.write_json({"message": "Logout effettuato"})

        self.write_json({"error": "Azione non valida"}, 404)


class TasksHandler(BaseHandler):

    async def get(self):
        user = self.require_auth()
        if not user:
            return

        tasks = await db_interface.GetTaskByUser(user["id"])
        items = [{
            "id": str(t["_id"]),
            "text": t["text"],
            "done": t["bCompleted"],
        } for t in tasks]

        self.write_json({"items": items})

    async def post(self):
        user = self.require_auth()
        if not user:
            return

        body = tornado.escape.json_decode(self.request.body or b"{}")
        text = body.get("text", "").strip()

        if not text:
            return self.write_json({"error": "Testo obbligatorio"}, 400)

        result = await db_interface.SetTask(user["id"], text)
        self.write_json({"id": str(result.inserted_id)}, 201)

    async def put(self, task_id):
        user = self.require_auth()
        if not user:
            return

        body = tornado.escape.json_decode(self.request.body or b"{}")
        bCompleted = body.get("bCompleted")

        await db_interface.UpdateTask(task_id, user["id"], bCompleted)
        self.write_json({"message": "Aggiornato"})

    async def delete(self, task_id):
        user = self.require_auth()
        if not user:
            return

        await db_interface.DelTask(task_id, user["id"])
        self.write_json({"message": "Eliminato"})


def make_app():
    return tornado.web.Application(
        [
            (r"/auth/(register|login|logout)", AuthHandler),

            (r"/tasks", TasksHandler),
            (r"/tasks/([a-f0-9]{24})", TasksHandler),

            (r"/", tornado.web.RedirectHandler, {"url": "/static/login.html"}),
        ],
        static_path="static",
        cookie_secret=COOKIE_SECRET,
        debug=True,
        autoreload=True,
    )

async def main():
    app = make_app()
    app.listen(8888)
    print(f"Server avviato su http://localhost:8888")
    await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer spento.")
