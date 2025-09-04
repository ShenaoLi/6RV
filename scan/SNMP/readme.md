# SNMP 脚本


## 探测：


### 清华:

    zmap-3.0.0， 见`zmap-3.0.0.zip`
    指令：

```bash
export probedata=303e02010330110204148bcf21020300ffe30401040201030410300e0400020100020100040004000400301404000400a00e020470bb654d0201000201003000

sudo zmap -M udp -p 161 --probe-args=hex:$probedata  -f saddr,timestamp_ts,timestamp_us,data -I itdk-run-20210305.addrs  [--gateway-mac <网卡的ip地址>] -o <输出文件>

```
其中， --gateway-mac 有可能无需添加而正常工作。 
其他可用的选项：
    `-n 100` 只获取100条，测试指令正确性

    `-B 512k` 限制发送速率为512k

    `--shards 10 --shard 0 --seed 1234 `
    `--shards 10 --shard 1 --seed 1234 `
    ......
    `--shards 10 --shard 9 --seed 1234 ` 按随机种子1234分成10份来获取

    `--list-output-fields` 查看可用的输出项


### 多伦多:
使用的zmap版本：
    https://github.com/tumi8/zmap.git
    zmap Development Build. Commit b2e8392 - Thu Nov 23 12:16:04 2023 +0100

如果遇到
```
zmap: unrecognized option '--blacklist-file=/etc/zmap/blacklist.conf'
```
解决方案是手动指定一个config file（如以下的命令） （否则一个默认的config file会被指定，其中包含--blacklist-file这个已经被替换成--blocklist-file的选项）。用到的`zmap.conf`和`zmap4.conf`也在此仓库中。

``` bash
sudo /home/ubuntu/snmp/zmapapp/sbin/zmap --config zmap.conf --ipv6-target-file ipv6.txt --ipv6-source-ip 2603:c021:4:3b7e:778a:58ac:ba48:b28b

sudo /home/ubuntu/snmp/zmapapp/sbin/zmap --config zmap4.conf -I itdk-run-20210305.addrs 

```

## 获取engine id
请按需设定extract/extract.py中输入文件的路径和输出文件夹的路径

```
cd extract
python extract.py
```

## 提取mac地址
(先完成获取engine id)
```
cd mac
python parse_mac.py 
```



