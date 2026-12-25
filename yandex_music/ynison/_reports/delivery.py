"""Отчёт, который ждёт отправки."""

from typing import Union

from yandex_music.ynison._reports.feedback_delivery import FeedbackDelivery
from yandex_music.ynison._reports.play_delivery import PlayDelivery
from yandex_music.ynison._reports.progress_delivery import ProgressDelivery

Delivery = Union[PlayDelivery, FeedbackDelivery, ProgressDelivery]
