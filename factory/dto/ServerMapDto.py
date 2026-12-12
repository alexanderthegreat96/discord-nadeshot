from typing import Optional, Dict, Any
from factory.dto.GuildDto import GuildDto
from factory.dto.MemberDto import MemberDto
from factory.dto.ChannelDto import ChannelDto
from factory.dto.MessageDto import MessageDto


class ServerMapDto:
    def __init__(self, payload: Dict[str, Any]):
        # raw payload values
        self._event: str = payload.get("event", "create")
        self._user: Optional[MemberDto] = (
            MemberDto.from_dict(payload["user"])
            if payload.get("user") is not None
            else None
        )
        self._channel: Optional[ChannelDto] = (
            ChannelDto.from_dict(payload["channel"])
            if payload.get("channel") is not None
            else None
        )
        self._server: Optional[GuildDto] = (
            GuildDto.from_dict(payload["server"])
            if payload.get("server") is not None
            else None
        )

        if self._event == "update":
            # edits carry two message dicts
            # messages are None when left out (no MESSAGE_CONTENT intent)
            self._old_message = (
                MessageDto.from_dict(payload["old_message"])
                if payload.get("old_message") is not None
                else None
            )
            self._new_message = (
                MessageDto.from_dict(payload["new_message"])
                if payload.get("new_message") is not None
                else None
            )
            self._message = None
        else:
            # create/delete carry a single message
            self._message = (
                MessageDto.from_dict(payload["message"])
                if payload.get("message") is not None
                else None
            )
            self._old_message = None
            self._new_message = None

    # ——— Getters ———

    @property
    def event(self) -> str:
        return self._event

    @property
    def message(self) -> Optional[MessageDto]:
        return self._message

    @property
    def old_message(self) -> Optional[MessageDto]:
        return self._old_message

    @property
    def new_message(self) -> Optional[MessageDto]:
        return self._new_message

    @property
    def user(self) -> Optional[MemberDto]:
        return self._user

    @property
    def channel(self) -> Optional[ChannelDto]:
        return self._channel

    @property
    def server(self) -> Optional[GuildDto]:
        return self._server

    # ——— Setters ———

    @event.setter
    def event(self, new_event: str):
        if new_event not in ("create", "update", "delete"):
            raise ValueError("event must be 'create', 'update', or 'delete'")
        self._event = new_event

    @message.setter
    def message(self, new_msg: MessageDto):
        if not isinstance(new_msg, MessageDto):
            raise TypeError("message must be a MessageDto")
        self._message = new_msg

    @user.setter
    def user(self, new_user: MemberDto):
        if not isinstance(new_user, MemberDto):
            raise TypeError("user must be a MemberDto")
        self._user = new_user

    @channel.setter
    def channel(self, new_channel: ChannelDto):
        if not isinstance(new_channel, ChannelDto):
            raise TypeError("channel must be a ChannelDto")
        self._channel = new_channel

    @server.setter
    def server(self, new_server: GuildDto):
        if not isinstance(new_server, GuildDto):
            raise TypeError("server must be a GuildDto")
        self._server = new_server

    def to_dict(self) -> Dict[str, Any]:
        return {
            "event": self._event,
            "message": self._message.to_dict() if self._message else None,
            "user": self._user.to_dict() if self._user else None,
            "channel": self._channel.to_dict() if self._channel else None,
            "server": self._server.to_dict() if self._server else None,
        }
