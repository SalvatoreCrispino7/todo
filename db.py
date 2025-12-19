
from bson import ObjectId


class DatabaseConf:
    def __init__(self, db):
        self.utenti = db["utenti"]
        self.tasks = db["tasks"]

    async def GetUserByEmail(self, strEmail: str):
        return await self.utenti.find_one({"email": strEmail})

    async def SetUser(self, strEmail: str, crypt_psw: bytes):
        return await self.utenti.insert_one({
            "email": strEmail,
            "password": crypt_psw
        })


    async def GetTaskByUser(self, strUser_id: str):
        cursor = self.tasks.find({"user_id": ObjectId(strUser_id)})
        return [t async for t in cursor]

    async def SetTask(self, strUser_id: str, strText: str):
        return await self.tasks.insert_one({
            "user_id": ObjectId(strUser_id),
            "text": strText,
            "bCompleted": False
        })

    async def UpdateTask(self, strTask_id: str, strUser_id: str, bCompleted: bool):
        return await self.tasks.update_one(
            {
                "_id": ObjectId(strTask_id),
                "user_id": ObjectId(strUser_id)
            },
            {"$set": {"bCompleted": bool(bCompleted)}}
        )

    async def DelTask(self, strTask_id: str, strUser_id: str):
        return await self.tasks.delete_one({
            "_id": ObjectId(strTask_id),
            "user_id": ObjectId(strUser_id)
        })

