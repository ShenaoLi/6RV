from itertools import islice
import json
from engine_id_analyser import analyse_engine_id

import binascii

from collections import Counter


def process_line(line, recorder):
    contents = line.split()
    if len(contents) < 3:
        return
    if contents[1] != "(base" or contents[2] != "16)":
        return

    mac_oui = contents[0]
    mac_oui = int(mac_oui, 16)

    organization = " ".join(contents[3:])

    recorder(mac_oui, organization)


lookup = {}


def record(mac_oui, organization, table):
    table[mac_oui] = organization


with open("mac.txt", "r") as f:
    for line in f:
        process_line(line, lambda a, b: record(a, b, lookup))

print(len(lookup))

result_v4 = "../extract/torando4/ok_result.json"
result_v6 = "../extract/torando6/ok_result.json"


class Recorder:
    def __init__(self):
        self.record = {}

    def insert(self, key, value):
        if key in self.record:
            self.record[key].append(value)
        else:
            self.record[key] = [value]


class Statistic:
    def __init__(self):
        self.notmac = 0
        self.error = 0
        self.ok = 0
        self.ok_alter = 0
        self.recorder = Recorder()

    def get_result(self):
        return {
            "not mac address": self.notmac,
            "ok with last 6 bytes as mac": self.ok,
            "ok with first 6 bytes as mac": self.ok_alter,
            "failed": self.error,
        }


def read_from_file(file: str, statistic: Statistic):
    with open(file, "r") as f:
        snmp_response = json.load(f)
        for key in snmp_response:
            print(key, snmp_response[key])
            data = snmp_response[key]
            engine_id = data["data"][0]
            print(key, engine_id)

            prase_result = analyse_engine_id(bytes.fromhex(engine_id))

            # print(prase_result)

            if prase_result["type"] != "mac":
                statistic.notmac += 1
                continue

            mac = prase_result["data"][1][-6:]
            mac_alternate = prase_result["data"][1][:6]

            # print(mac)

            mac = binascii.hexlify(mac)
            mac_alternate = binascii.hexlify(mac_alternate)

            oui = mac[:6].decode()
            oui_alternate = mac_alternate[:6].decode()

            # print(oui)
            result = None
            try:

                result = lookup[int(oui, 16)]
                statistic.recorder.insert(result, key)
                statistic.ok += 1
            except KeyError:

                try:
                    result = lookup[int(oui_alternate, 16)]
                    statistic.recorder.insert(result, key)
                    statistic.ok_alter += 1
                    # input()

                except:
                    print(mac, prase_result, engine_id)
                    statistic.error += 1
            except:
                print(prase_result, engine_id)
                statistic.error += 1

            if result:
                yield result


statistic_v4 = Statistic()
count_v4 = sorted(
    Counter(read_from_file(result_v4, statistic=statistic_v4)).items(),
    key=lambda x: x[1],
    reverse=True,
)


statistic_v6 = Statistic()
count_v6 = sorted(
    Counter(read_from_file(result_v6, statistic=statistic_v6)).items(),
    key=lambda x: x[1],
    reverse=True,
)


with open("statistic_v4.json", "w") as f:
    json.dump({"statistic": statistic_v4.get_result(), "data": count_v4}, f, indent=4)


with open("statistic_v6.json", "w") as f:
    json.dump({"statistic": statistic_v6.get_result(), "data": count_v6}, f, indent=4)

with open("record_v4.json", "w") as f:
    json.dump(statistic_v4.recorder.record, f, indent=4)

with open("record_v6.json", "w") as f:
    json.dump(statistic_v6.recorder.record, f, indent=4)
