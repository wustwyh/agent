# -*- coding: utf-8 -*-
'''
This Source Code Form is subject to the terms of the Mozilla
Public License, v. 2.0. If a copy of the MPL was not distributed
with this file, You can obtain one at http://mozilla.org/MPL/2.0/.
'''
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import communication
import utils


class MockWebSocket(object):
    DATA_STRING = communication.WebSocket.DATA_STRING
    DATA_BYTES = communication.WebSocket.DATA_BYTES

    def __init__(self):
        self.received = []

    def fire_data(self, tp, dt):
        self.received.append((tp, dt))


def test_single_text_frame():
    ws = MockWebSocket()
    reader = communication.WebSocketReader(ws)
    result = reader._handle_data_frame(1, 1, utils.str_to_bytes("hello", "utf8"))
    assert result == (ws.DATA_STRING, "hello"), result


def test_fragmented_text():
    ws = MockWebSocket()
    reader = communication.WebSocketReader(ws)
    assert reader._handle_data_frame(0, 1, utils.str_to_bytes("hel", "utf8")) is None
    assert reader._handle_data_frame(0, 0, utils.str_to_bytes("lo ", "utf8")) is None
    result = reader._handle_data_frame(1, 0, utils.str_to_bytes("world", "utf8"))
    assert result == (ws.DATA_STRING, "hello world"), result


def test_fragmented_binary():
    ws = MockWebSocket()
    reader = communication.WebSocketReader(ws)
    assert reader._handle_data_frame(0, 2, utils.bytes_init(2)) is None
    result = reader._handle_data_frame(1, 0, utils.bytes_init(3))
    assert result[0] == ws.DATA_BYTES, result[0]
    assert len(result[1]) == 5, len(result[1])


def test_fragmentation_resets_after_complete():
    ws = MockWebSocket()
    reader = communication.WebSocketReader(ws)
    reader._handle_data_frame(0, 1, utils.str_to_bytes("a", "utf8"))
    reader._handle_data_frame(1, 0, utils.str_to_bytes("b", "utf8"))
    assert reader._fragmented_type is None
    assert reader._fragmented_data == []


if __name__ == "__main__":
    test_single_text_frame()
    test_fragmented_text()
    test_fragmented_binary()
    test_fragmentation_resets_after_complete()
    print("OK")
