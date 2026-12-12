"""单路记录。行号由文件位置给出，不随选段改变。"""
from struct import Struct

ROW = Struct('<QIHBB')  # tick, sector, tag, number of sectors, phase
PHASES = ('读发起', '读完成', '写发起', '写完成')


def event(raw, offset, lane, index):
    tick, sector, tag, length, phase = ROW.unpack_from(raw, offset)
    return tick, lane, index, tag, PHASES[phase], sector, length
