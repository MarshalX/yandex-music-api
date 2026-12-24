Подготовка файлов к загрузке на сервер
======================================

.. automodule:: yandex_music.utils.upload_file
   :members:
   :exclude-members: name, content, content_type, body

.. py:data:: UploadFileType
   :module: yandex_music.utils.upload_file

   Файл для загрузки. Подходит любое из значений:

   - содержимое: :obj:`bytes`, :obj:`bytearray` или :obj:`memoryview`;
   - путь: :obj:`str` или :obj:`os.PathLike`;
   - файл, открытый в двоичном режиме.
