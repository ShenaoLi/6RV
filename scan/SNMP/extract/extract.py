from read import decode

error = 0
ok = 0
empty = 0


ok_result = {}
empty_result = set()
error_result = {}


import os

# file_name = "result.txt"
# folder_name = "tsinghua"

# file_name = "800k.txt"
# folder_name = "tsinghua800k"

# file_name = "result4_v6.txt"
# folder_name = "torando6"

file_name = "torando_v4.txt"
folder_name = "torando4"

if os.path.exists(folder_name):
    print(f"Error: The folder '{folder_name}' already exists.")
    # exit(1)
else:
    os.mkdir(folder_name)
    print(f"Folder '{folder_name}' created successfully.")


for _ in range(1):
    file = file_name
    with open(file, "r") as f:
        next(f)
        for line in f:
            try:
                [ip, s, us, content] = line.strip().split(",")

                if content:
                    result = decode(content)
                    # output = (ip, s , us, result)
                    # print(output)
                    output = {
                        "receive_time": int(s) * 1_000_000 + int(us),
                        "data": result,
                    }
                    ok_result[ip] = output
                    ok += 1
                    print(ok, error, empty)
                    if ip in error_result:
                        del error_result[ip]
                    if ip in empty_result:
                        empty_result.remove(ip)
                else:
                    if ip in error_result or ip in empty_result:
                        continue
                    empty += 1
                    empty_result.add(ip)
                    print(ok, error, empty)
            except Exception as e:
                print(e)
                print(line)
                if ip in ok_result or ip in empty_result:
                    continue
                error_result[ip] = {
                    "receive_time": int(s) * 1_000_000 + int(us),
                    "data": line.strip().split(",")[-1],
                }
                error += 1
                print(ok, error, empty)


print(error, ok)

import json

print(len(ok_result), len(empty_result), len(error_result))

statistic = {
    "ok": len(ok_result),
    "empty": len(empty_result),
    "error": len(error_result),
}


json.dump(ok_result, open(folder_name + "/ok_result.json", "w"))
json.dump(list(empty_result), open(folder_name + "/empty_result.json", "w"))
json.dump(error_result, open(folder_name + "/error_result.json", "w"))
json.dump(statistic, open(folder_name + "/statistic.json", "w"))
