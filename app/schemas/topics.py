from pydantic import BaseModel


class DeleteTopicIn(BaseModel):
    delete_images: bool = False


class DeleteTopicOut(BaseModel):
    deleted: bool
    deleted_images: int
    ignored_images: int
