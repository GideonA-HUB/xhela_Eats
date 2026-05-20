import json

from channels.generic.websocket import AsyncWebsocketConsumer


class OrderConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get("user")
        if not user or not user.is_authenticated:
            await self.close()
            return

        self.groups = []
        role = user.role

        if role == "customer":
            self.groups.append(f"customer_{user.id}")
        elif role == "vendor" and hasattr(user, "vendor_profile"):
            self.groups.append(f"vendor_{user.vendor_profile.id}")
        elif role == "rider":
            self.groups.append(f"rider_{user.id}")
        elif role in ("owner_admin", "support_admin"):
            self.groups.append("admin_orders")

        for group in self.groups:
            await self.channel_layer.group_add(group, self.channel_name)

        await self.accept()

    async def disconnect(self, close_code):
        for group in getattr(self, "groups", []):
            await self.channel_layer.group_discard(group, self.channel_name)

    async def order_message(self, event):
        await self.send(text_data=json.dumps(event["data"]))
