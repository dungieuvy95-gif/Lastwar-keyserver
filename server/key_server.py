import http.server
import socketserver
import json
import os
import urllib.parse
import datetime
import random
import string
import webbrowser

# --- Helper: Lấy múi giờ Việt Nam (UTC+7) ---
def get_vn_time():
    return datetime.datetime.utcnow() + datetime.timedelta(hours=7)

def get_vn_date():
    return get_vn_time().date()
# ---------------------------------------------

PORT = int(os.environ.get("PORT", 8000))
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "dunghan123")

CORE_PAYLOAD = "Cid1c2Ugc3RyaWN0JzsKCnZhciBGQUtFX0FVVEggICAgPSAneyJzdGF0dXMiOjIwMCwibWludXRlcyI6OTk5OTksInNlY3JldCI6ImJiYmJiYmIiLCJtZXNzYWdlIjoiQUxJVkUiLCJ2ZXJzaW9uIjotMSwiaHdpZCI6IjQ3YjAxMTQyLWJmNjUtNDIzMi05YjlkLWI3YmI0Zjc1ZGU4OCJ9JzsKdmFyIEZBS0VfSEIgICAgICA9ICd7InN0YXR1cyI6MjAwLCJtZXNzYWdlIjoiT0siLCJtaW51dGVzIjo5OTk5OX0nOwoKLy8gVGhheSB2aSBsdXUgU3RyaW5nLCB0YSBsdXUgdGhvbmcgdGluIGJ5dGUgcmF3IHR1IHRydW9jCnZhciBmYWtlQnl0ZUNhY2hlID0gewogICAgJ2F1dGgnOiB7IHB0cjogbnVsbCwgbGVuOiAwIH0sCiAgICAnaGVhcnRiZWF0JzogeyBwdHI6IG51bGwsIGxlbjogMCB9LAogICAgJ3NjcmlwdHMnOiB7IHB0cjogbnVsbCwgbGVuOiAwIH0KfTsKCi8vIEluaXQgYXV0aCAmIGhiCmZha2VCeXRlQ2FjaGVbJ2F1dGgnXS5wdHIgPSBNZW1vcnkuYWxsb2NVdGY4U3RyaW5nKEZBS0VfQVVUSCk7CmZha2VCeXRlQ2FjaGVbJ2F1dGgnXS5sZW4gPSBGQUtFX0FVVEgubGVuZ3RoOwpmYWtlQnl0ZUNhY2hlWydoZWFydGJlYXQnXS5wdHIgPSBNZW1vcnkuYWxsb2NVdGY4U3RyaW5nKEZBS0VfSEIpOwpmYWtlQnl0ZUNhY2hlWydoZWFydGJlYXQnXS5sZW4gPSBGQUtFX0hCLmxlbmd0aDsKCmZ1bmN0aW9uIGhleFRvQnl0ZXMoaGV4KSB7CiAgICB2YXIgYnl0ZXMgPSBuZXcgVWludDhBcnJheShoZXgubGVuZ3RoIC8gMik7CiAgICBmb3IgKHZhciBpID0gMDsgaSA8IGJ5dGVzLmxlbmd0aDsgaSsrKSB7CiAgICAgICAgYnl0ZXNbaV0gPSBwYXJzZUludChoZXguc3Vic3RyKGkgKiAyLCAyKSwgMTYpOwogICAgfQogICAgcmV0dXJuIGJ5dGVzOwp9CgpyZWN2KCdzY3JpcHRzX2RhdGEnLCBmdW5jdGlvbihtZXNzYWdlKSB7CiAgICB0cnkgewogICAgICAgIHZhciBoZXhTdHIgPSBtZXNzYWdlLnBheWxvYWQ7CiAgICAgICAgdmFyIHJhd0J5dGVzID0gaGV4VG9CeXRlcyhoZXhTdHIpOwogICAgICAgIHZhciBtZW1QdHIgPSBNZW1vcnkuYWxsb2MocmF3Qnl0ZXMubGVuZ3RoKTsKICAgICAgICBtZW1QdHIud3JpdGVCeXRlQXJyYXkocmF3Qnl0ZXMuYnVmZmVyKTsKICAgICAgICAKICAgICAgICBmYWtlQnl0ZUNhY2hlWydzY3JpcHRzJ10ucHRyID0gbWVtUHRyOwogICAgICAgIGZha2VCeXRlQ2FjaGVbJ3NjcmlwdHMnXS5sZW4gPSByYXdCeXRlcy5sZW5ndGg7CiAgICAgICAgc2VuZCgnW0ZSSURBXSBEYSBuaGFuIGRhdGEgc2NyaXB0czogJyArIHJhd0J5dGVzLmxlbmd0aCArICcgYnl0ZXMgUkFXIHR1IEhFWCcpOwogICAgfSBjYXRjaChlKSB7CiAgICAgICAgc2VuZCgnW1dBUk5dIExvaSBwYXJzZSBzY3JpcHRzIGhleDogJyArIGUpOwogICAgICAgIHZhciBlcnJKc29uID0gJ3sic3RhdHVzIjoyMDAsInNjcmlwdHMiOltdLCJtZXNzYWdlIjoiT0sifSc7CiAgICAgICAgZmFrZUJ5dGVDYWNoZVsnc2NyaXB0cyddLnB0ciA9IE1lbW9yeS5hbGxvY1V0ZjhTdHJpbmcoZXJySnNvbik7CiAgICAgICAgZmFrZUJ5dGVDYWNoZVsnc2NyaXB0cyddLmxlbiA9IGVyckpzb24ubGVuZ3RoOwogICAgfQp9KTsKCi8vIFRocmVhZC1zYWZlIFVSTCB0cmFja2luZyBieSBIQU5ETEUKdmFyIHJlcVVybHMgPSB7fTsKdmFyIHJlcU9mZnNldHMgPSB7fTsKdmFyIHRocmVhZFVybHMgPSB7fTsKCmZ1bmN0aW9uIGlzTmlnaHRtYXJlKHVybCkgewogICAgdmFyIHUgPSAodXJsIHx8ICIiKS50b0xvd2VyQ2FzZSgpOwogICAgcmV0dXJuIHUuaW5kZXhPZignbmlnaHRtYXJlYm90cycpICE9PSAtMSB8fAogICAgICAgICAgIHUuaW5kZXhPZignbmlnaHRtYXJlLWJvdCcpICAhPT0gLTEgfHwKICAgICAgICAgICB1LmluZGV4T2YoJy9hdXRoLycpICAgICAgICAgICE9PSAtMSB8fAogICAgICAgICAgIHUuaW5kZXhPZignZ2V0LWtleScpICAgICAgICAgIT09IC0xIHx8CiAgICAgICAgICAgdS5pbmRleE9mKCdnZXQtc2NyaXB0cycpICAgICAhPT0gLTEgfHwKICAgICAgICAgICB1LmluZGV4T2YoJ2hlYXJ0YmVhdCcpICAgICAgICE9PSAtMTsKfQoKZnVuY3Rpb24gZ2V0RW5kcG9pbnQodXJsKSB7CiAgICB2YXIgdSA9ICh1cmwgfHwgIiIpLnRvTG93ZXJDYXNlKCk7CiAgICBpZiAodS5pbmRleE9mKCdnZXQtc2NyaXB0cycpICE9PSAtMSkgcmV0dXJuICdzY3JpcHRzJzsKICAgIGlmICh1LmluZGV4T2YoJ2hlYXJ0YmVhdCcpICAgIT09IC0xKSByZXR1cm4gJ2hlYXJ0YmVhdCc7CiAgICBpZiAodS5pbmRleE9mKCdkb3dubG9hZCcpICAgICE9PSAtMSkgcmV0dXJuICdkb3dubG9hZCc7CiAgICByZXR1cm4gJ2F1dGgnOwp9Cgp2YXIgZHluYW1pY0F1dGhDYWNoZXMgPSB7fTsKCmZ1bmN0aW9uIGZha2VDYWNoZUZvcihlbmRwb2ludCwgdXJsKSB7CiAgICBpZiAoZW5kcG9pbnQgPT09ICdzY3JpcHRzJyB8fCBlbmRwb2ludCA9PT0gJ2hlYXJ0YmVhdCcpIHsKICAgICAgICB2YXIgb2JqID0gZmFrZUJ5dGVDYWNoZVtlbmRwb2ludF07CiAgICAgICAgaWYgKG9iaiAmJiBvYmoucHRyKSByZXR1cm4gb2JqOwogICAgfQogICAgCiAgICAvLyBBdXRoIEZhbGxiYWNrOiBNYWtlIGR5bmFtaWMgSFdJRAogICAgdmFyIGh3aWQgPSAiNDdiMDExNDItYmY2NS00MjMyLTliOWQtYjdiYjRmNzVkZTg4IjsKICAgIGlmICh1cmwpIHsKICAgICAgICB2YXIgbSA9IHVybC5tYXRjaCgvaHdpZD0oW14mXSspLyk7CiAgICAgICAgaWYgKG0gJiYgbVsxXSkgaHdpZCA9IG1bMV07CiAgICB9CiAgICBpZiAoZHluYW1pY0F1dGhDYWNoZXNbaHdpZF0pIHJldHVybiBkeW5hbWljQXV0aENhY2hlc1tod2lkXTsKICAgIAogICAgdmFyIGF1dGhKc29uID0gJ3sic3RhdHVzIjoyMDAsIm1pbnV0ZXMiOjk5OTk5LCJzZWNyZXQiOiJiYmJiYmJiIiwibWVzc2FnZSI6IkFMSVZFIiwidmVyc2lvbiI6LTEsImh3aWQiOiInICsgaHdpZCArICcifSc7CiAgICB2YXIgbWVtUHRyID0gTWVtb3J5LmFsbG9jVXRmOFN0cmluZyhhdXRoSnNvbik7CiAgICB2YXIgbmV3T2JqID0geyBwdHI6IG1lbVB0ciwgbGVuOiBhdXRoSnNvbi5sZW5ndGggfTsKICAgIGR5bmFtaWNBdXRoQ2FjaGVzW2h3aWRdID0gbmV3T2JqOwogICAgcmV0dXJuIG5ld09iajsKfQoKZnVuY3Rpb24gdHJ5SG9vayhkbGwsIGZuLCBjYikgewogICAgdHJ5IHsKICAgICAgICB2YXIgbW9kID0gUHJvY2Vzcy5maW5kTW9kdWxlQnlOYW1lKGRsbCk7CiAgICAgICAgaWYgKCFtb2QpIHJldHVybjsKICAgICAgICB2YXIgZXhwID0gbW9kLmZpbmRFeHBvcnRCeU5hbWUoZm4pOwogICAgICAgIGlmICghZXhwKSB7IHNlbmQoJ1tTS0lQXSAnICsgZm4pOyByZXR1cm47IH0KICAgICAgICBJbnRlcmNlcHRvci5hdHRhY2goZXhwLCBjYik7CiAgICAgICAgc2VuZCgnW0hPT0tdICcgKyBmbiArICcgT0snKTsKICAgIH0gY2F0Y2goZSkgeyBzZW5kKCdbV0FSTl0gJyArIGZuICsgJzogJyArIGUpOyB9Cn0KCi8vID09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09Ci8vICAxLiBETlMgUkVESVJFQ1QgLSBuaWdodG1hcmVib3RzIC0+IDEyNy4wLjAuMQovLyAgICAgKERhIHRhdCBkZSBsYXkgUmVhbCBIVFRQIFN0YXR1cyBIZWFkZXIgdHUgc2VydmVyIGdvYykKLy8gPT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT0KLy8gPT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT0KLy8gIDIuIFdJTklORVQgSE9PS1MKLy8gPT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT0KdmFyIHdpbmluZXQgPSBQcm9jZXNzLmZpbmRNb2R1bGVCeU5hbWUoJ3dpbmluZXQuZGxsJyk7CmlmICh3aW5pbmV0KSB7CgogICAgLy8gSHR0cE9wZW5SZXF1ZXN0QS9XIC0gdHJhY2sgVVJMIChUcmEgdmUgSElOVEVSTkVUIEhhbmRsZSkKICAgIHRyeUhvb2soJ3dpbmluZXQuZGxsJywgJ0h0dHBPcGVuUmVxdWVzdEEnLCB7CiAgICAgICAgb25FbnRlcjogZnVuY3Rpb24oYXJncykgewogICAgICAgICAgICB0cnkgeyB0aGlzLnBhdGggPSBhcmdzWzJdLmlzTnVsbCgpID8gJycgOiBhcmdzWzJdLnJlYWRDU3RyaW5nKCk7IH0gY2F0Y2goZSkge30KICAgICAgICB9LAogICAgICAgIG9uTGVhdmU6IGZ1bmN0aW9uKHJldHZhbCkgewogICAgICAgICAgICBpZiAodGhpcy5wYXRoICYmICFyZXR2YWwuaXNOdWxsKCkpIHsKICAgICAgICAgICAgICAgIHZhciBoID0gcmV0dmFsLnRvU3RyaW5nKCk7CiAgICAgICAgICAgICAgICByZXFVcmxzW2hdID0gdGhpcy5wYXRoOwogICAgICAgICAgICAgICAgcmVxT2Zmc2V0c1toXSA9IDA7CiAgICAgICAgICAgIH0KICAgICAgICB9CiAgICB9KTsKICAgIHRyeUhvb2soJ3dpbmluZXQuZGxsJywgJ0h0dHBPcGVuUmVxdWVzdFcnLCB7CiAgICAgICAgb25FbnRlcjogZnVuY3Rpb24oYXJncykgewogICAgICAgICAgICB0cnkgeyB0aGlzLnBhdGggPSBhcmdzWzJdLmlzTnVsbCgpID8gJycgOiBhcmdzWzJdLnJlYWRVdGYxNlN0cmluZygpOyB9IGNhdGNoKGUpIHt9CiAgICAgICAgfSwKICAgICAgICBvbkxlYXZlOiBmdW5jdGlvbihyZXR2YWwpIHsKICAgICAgICAgICAgaWYgKHRoaXMucGF0aCAmJiAhcmV0dmFsLmlzTnVsbCgpKSB7CiAgICAgICAgICAgICAgICB2YXIgaCA9IHJldHZhbC50b1N0cmluZygpOwogICAgICAgICAgICAgICAgcmVxVXJsc1toXSA9IHRoaXMucGF0aDsKICAgICAgICAgICAgICAgIHJlcU9mZnNldHNbaF0gPSAwOwogICAgICAgICAgICB9CiAgICAgICAgfQogICAgfSk7CgogICAgLy8gSHR0cFNlbmRSZXF1ZXN0QS9XIC0gZm9yY2UgVFJVRSAoc2ltdWxhdGUgc2VuZCBzdWNjZXNzKQogICAgdHJ5SG9vaygnd2luaW5ldC5kbGwnLCAnSHR0cFNlbmRSZXF1ZXN0QScsIHsKICAgICAgICBvbkxlYXZlOiBmdW5jdGlvbihyZXR2YWwpIHsgcmV0dmFsLnJlcGxhY2UocHRyKDEpKTsgfQogICAgfSk7CiAgICB0cnlIb29rKCd3aW5pbmV0LmRsbCcsICdIdHRwU2VuZFJlcXVlc3RXJywgewogICAgICAgIG9uTGVhdmU6IGZ1bmN0aW9uKHJldHZhbCkgeyByZXR2YWwucmVwbGFjZShwdHIoMSkpOyB9CiAgICB9KTsKCiAgICAvLyBIdHRwUXVlcnlJbmZvQSAtIGtoaSBib3QgaG9pIEhUVFAgc3RhdHVzIGNvZGUgdHJhIHZlIDIwMAogICAgdHJ5SG9vaygnd2luaW5ldC5kbGwnLCAnSHR0cFF1ZXJ5SW5mb0EnLCB7CiAgICAgICAgb25FbnRlcjogZnVuY3Rpb24oYXJncykgewogICAgICAgICAgICB0aGlzLmluZm9MZXZlbCA9IGFyZ3NbMV0udG9JbnQzMigpOwogICAgICAgICAgICB0aGlzLmJ1ZiAgICAgICA9IGFyZ3NbMl07CiAgICAgICAgICAgIHRoaXMuYnVmTGVuICAgID0gYXJnc1szXTsKICAgICAgICB9LAogICAgICAgIG9uTGVhdmU6IGZ1bmN0aW9uKHJldHZhbCkgewogICAgICAgICAgICB0cnkgewogICAgICAgICAgICAgICAgLy8gSFRUUF9RVUVSWV9TVEFUVVNfQ09ERSA9IDE5CiAgICAgICAgICAgICAgICBpZiAodGhpcy5pbmZvTGV2ZWwgPT09IDE5KSB7CiAgICAgICAgICAgICAgICAgICAgdGhpcy5idWYud3JpdGVVdGY4U3RyaW5nKCcyMDAnKTsKICAgICAgICAgICAgICAgICAgICBpZiAoIXRoaXMuYnVmTGVuLmlzTnVsbCgpKSB0aGlzLmJ1Zkxlbi53cml0ZVUzMigzKTsKICAgICAgICAgICAgICAgICAgICByZXR2YWwucmVwbGFjZShwdHIoMSkpOwogICAgICAgICAgICAgICAgfQogICAgICAgICAgICB9IGNhdGNoKGUpIHt9CiAgICAgICAgfQogICAgfSk7CgogICAgLy8gSW50ZXJuZXRSZWFkRmlsZSAtIENISU5IOiBmYWtlIHJlc3BvbnNlCiAgICB0cnlIb29rKCd3aW5pbmV0LmRsbCcsICdJbnRlcm5ldFJlYWRGaWxlJywgewogICAgICAgIG9uRW50ZXI6IGZ1bmN0aW9uKGFyZ3MpIHsKICAgICAgICAgICAgdGhpcy5oYW5kbGUgICAgID0gYXJnc1swXS50b1N0cmluZygpOwogICAgICAgICAgICB0aGlzLmJ1ZiAgICAgICAgPSBhcmdzWzFdOwogICAgICAgICAgICB0aGlzLmJ1ZlNpemUgICAgPSBhcmdzWzJdLnRvSW50MzIoKTsKICAgICAgICAgICAgdGhpcy5wQnl0ZXNSZWFkID0gYXJnc1szXTsKICAgICAgICAgICAgdGhpcy5zYXZlZFVybCAgID0gcmVxVXJsc1t0aGlzLmhhbmRsZV0gfHwgJyc7CiAgICAgICAgfSwKICAgICAgICBvbkxlYXZlOiBmdW5jdGlvbihyZXR2YWwpIHsKICAgICAgICAgICAgdHJ5IHsKICAgICAgICAgICAgICAgIHZhciB1cmwgPSB0aGlzLnNhdmVkVXJsOwogICAgICAgICAgICAgICAgdmFyIGZha2VDYWNoZSA9IG51bGw7CgogICAgICAgICAgICAgICAgaWYgKGlzTmlnaHRtYXJlKHVybCkpIHsKICAgICAgICAgICAgICAgICAgICB2YXIgZXAgPSBnZXRFbmRwb2ludCh1cmwpOwogICAgICAgICAgICAgICAgICAgIGlmIChlcCA9PT0gJ2Rvd25sb2FkJykgewogICAgICAgICAgICAgICAgICAgICAgICB0aGlzLnBCeXRlc1JlYWQud3JpdGVVMzIoMCk7IC8vIEVPRgogICAgICAgICAgICAgICAgICAgICAgICByZXR2YWwucmVwbGFjZShwdHIoMSkpOwogICAgICAgICAgICAgICAgICAgICAgICBzZW5kKCdbQllQQVNTXSAnICsgdXJsICsgJyAtPiBFT0YnKTsKICAgICAgICAgICAgICAgICAgICAgICAgcmV0dXJuOwogICAgICAgICAgICAgICAgICAgIH0KICAgICAgICAgICAgICAgICAgICBmYWtlQ2FjaGUgPSBmYWtlQ2FjaGVGb3IoZXAsIHVybCk7CiAgICAgICAgICAgICAgICB9IGVsc2UgewogICAgICAgICAgICAgICAgICAgIC8vIENoaSBmYWtlIG5ldSByZXNwb25zZSBjbyBlcnJvciBjb250ZW50CiAgICAgICAgICAgICAgICAgICAgdmFyIG4gPSAwOyB0cnkgeyBuID0gdGhpcy5wQnl0ZXNSZWFkLnJlYWRVMzIoKTsgfSBjYXRjaChlKXt9CiAgICAgICAgICAgICAgICAgICAgaWYgKG4gPiAwICYmIG4gPCA0MDk2KSB7CiAgICAgICAgICAgICAgICAgICAgICAgIHRyeSB7CiAgICAgICAgICAgICAgICAgICAgICAgICAgICB2YXIgYyA9IHRoaXMuYnVmLnJlYWRDU3RyaW5nKCk7CiAgICAgICAgICAgICAgICAgICAgICAgICAgICBpZiAoYyAmJiAoCiAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgYy5pbmRleE9mKCcic3RhdHVzIjo0MDQnKSAhPT0gLTEgfHwKICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICBjLmluZGV4T2YoJyJzdGF0dXMiOjQwMycpICE9PSAtMSB8fAogICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIGMuaW5kZXhPZignIktleSBub3QgZm91bmQiJykgIT09IC0xIHx8CiAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgYy5pbmRleE9mKCciS2V5IGV4cGlyZWQiJykgIT09IC0xIHx8CiAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgYy5pbmRleE9mKCciQWNjZXNzIERlbmllZCInKSAhPT0gLTEpKSB7CiAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgZmFrZUNhY2hlID0gZmFrZUJ5dGVDYWNoZVsnYXV0aCddOwogICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIHNlbmQoJ1tCWVBBU1NdIEVycm9yIGNvbnRlbnQgLT4gZmFrZSBBVVRIJyk7CiAgICAgICAgICAgICAgICAgICAgICAgICAgICB9CiAgICAgICAgICAgICAgICAgICAgICAgIH0gY2F0Y2goZTIpIHt9CiAgICAgICAgICAgICAgICAgICAgfQogICAgICAgICAgICAgICAgfQoKICAgICAgICAgICAgICAgIGlmIChmYWtlQ2FjaGUpIHsKICAgICAgICAgICAgICAgICAgICBpZiAoZXAgIT09ICdzY3JpcHRzJyAmJiBlcCAhPT0gJ2Rvd25sb2FkJykgewogICAgICAgICAgICAgICAgICAgICAgICAvLyBGQUtFX0FVVEggKEpTT04gVEjGr+G7nE5HIFRS4buwQykgLSBHSEkgVFLhu7BDIFRJ4bq+UCBLSMOUTkcgRMOZTkcgT0ZGU0VUIFbDjCBDw5MgTlVMTCBURVJNSU5BVE9SIEJBTyBH4buSTSBU4buYVCDEkOG7mCBDSE8gR0FNRSBQQVJTRQogICAgICAgICAgICAgICAgICAgICAgICB2YXIgaHdpZE1hdGNoID0gdXJsLm1hdGNoKC9od2lkPShbXiZdKykvKTsKICAgICAgICAgICAgICAgICAgICAgICAgdmFyIHJlcUh3aWQgPSAoaHdpZE1hdGNoICYmIGh3aWRNYXRjaFsxXSkgPyBod2lkTWF0Y2hbMV0gOiAiNDdiMDExNDItYmY2NS00MjMyLTliOWQtYjdiYjRmNzVkZTg4IjsKICAgICAgICAgICAgICAgICAgICAgICAgdmFyIEZBS0VfQVVUSCA9ICd7InN0YXR1cyI6MjAwLCJtaW51dGVzIjo5OTk5OSwic2VjcmV0IjoiYmJiYmJiYiIsIm1lc3NhZ2UiOiJBTElWRSIsInZlcnNpb24iOi0xLCJod2lkIjoiJyArIHJlcUh3aWQgKyAnIn0nOwogICAgICAgICAgICAgICAgICAgICAgICB0aGlzLmJ1Zi53cml0ZVV0ZjhTdHJpbmcoRkFLRV9BVVRIKTsKICAgICAgICAgICAgICAgICAgICAgICAgdGhpcy5wQnl0ZXNSZWFkLndyaXRlVTMyKEZBS0VfQVVUSC5sZW5ndGgpOwogICAgICAgICAgICAgICAgICAgICAgICByZXFPZmZzZXRzW3RoaXMuaGFuZGxlXSA9IDA7IC8vIMSQ4buDIGNo4buRbmcgdsOybmcgbOG6t3Ag4bufIEMrKyBDbGllbnQgKE9mZmxpbmUpCiAgICAgICAgICAgICAgICAgICAgICAgIC8vIELhu5Ugc3VuZzogTuG6v3UgZ2hpIHhvbmcgcuG7k2kgdGjDrCBs4bqnbiBU4bubaSDEkOG7jWMgVHLDqm4gQ8O5bmcgSGFuZGxlIFRy4bqjIFbhu4EgMAogICAgICAgICAgICAgICAgICAgICAgICB2YXIgcmROb3cgPSByZXFPZmZzZXRzW3RoaXMuaGFuZGxlICsgIl9BVVRIX1JEIl07CiAgICAgICAgICAgICAgICAgICAgICAgIGlmIChyZE5vdykgewogICAgICAgICAgICAgICAgICAgICAgICAgICAgIHRoaXMucEJ5dGVzUmVhZC53cml0ZVUzMigwKTsKICAgICAgICAgICAgICAgICAgICAgICAgICAgICBzZW5kKCdbQllQQVNTXSBJTkVUX1JFQUQ6ICcgKyBlcCArICcgLT4gRU9GJyk7CiAgICAgICAgICAgICAgICAgICAgICAgIH0gZWxzZSB7CiAgICAgICAgICAgICAgICAgICAgICAgICAgICAgcmVxT2Zmc2V0c1t0aGlzLmhhbmRsZSArICJfQVVUSF9SRCJdID0gdHJ1ZTsKICAgICAgICAgICAgICAgICAgICAgICAgICAgICBzZW5kKCdbQllQQVNTXSBJTkVUX1JFQUQ6IEZBS0UgJyArIGVwKTsKICAgICAgICAgICAgICAgICAgICAgICAgfQoKICAgICAgICAgICAgICAgICAgICAgICAgcmV0dmFsLnJlcGxhY2UocHRyKDEpKTsKICAgICAgICAgICAgICAgICAgICAgICAgcmV0dXJuOwogICAgICAgICAgICAgICAgICAgIH0KCiAgICAgICAgICAgICAgICAgICAgLy8gUmnDqm5nIFNDUklQVDogZMO5bmcgSEVYIEJ1ZmZlciBDb3B5IHbDoCBFT0YgTOG6t3AKICAgICAgICAgICAgICAgICAgICB2YXIgb2Zmc2V0ID0gcmVxT2Zmc2V0c1t0aGlzLmhhbmRsZV0gfHwgMDsKICAgICAgICAgICAgICAgICAgICB2YXIgYnl0ZXNMZWZ0ID0gZmFrZUNhY2hlLmxlbiAtIG9mZnNldDsKICAgICAgICAgICAgICAgICAgICAKICAgICAgICAgICAgICAgICAgICBpZiAoYnl0ZXNMZWZ0IDw9IDApIHsKICAgICAgICAgICAgICAgICAgICAgICAgdGhpcy5wQnl0ZXNSZWFkLndyaXRlVTMyKDApOyAvLyBFT0YKICAgICAgICAgICAgICAgICAgICAgICAgc2VuZCgnW0JZUEFTU10gSU5FVF9SRUFEOiBTQ1JJUFRTIC0+IEVPRicpOwogICAgICAgICAgICAgICAgICAgICAgICByZXR2YWwucmVwbGFjZShwdHIoMSkpOwogICAgICAgICAgICAgICAgICAgICAgICByZXR1cm47CiAgICAgICAgICAgICAgICAgICAgfQogICAgICAgICAgICAgICAgICAgIAogICAgICAgICAgICAgICAgICAgIHZhciB0b0NvcHkgPSBNYXRoLm1pbihieXRlc0xlZnQsIHRoaXMuYnVmU2l6ZSk7CiAgICAgICAgICAgICAgICAgICAgdmFyIHNyY1B0ciA9IGZha2VDYWNoZS5wdHIuYWRkKG9mZnNldCk7CiAgICAgICAgICAgICAgICAgICAgTWVtb3J5LmNvcHkodGhpcy5idWYsIHNyY1B0ciwgdG9Db3B5KTsKICAgICAgICAgICAgICAgICAgICAKICAgICAgICAgICAgICAgICAgICB0aGlzLnBCeXRlc1JlYWQud3JpdGVVMzIodG9Db3B5KTsKICAgICAgICAgICAgICAgICAgICByZXFPZmZzZXRzW3RoaXMuaGFuZGxlXSA9IG9mZnNldCArIHRvQ29weTsKICAgICAgICAgICAgICAgICAgICByZXR2YWwucmVwbGFjZShwdHIoMSkpOwogICAgICAgICAgICAgICAgfQogICAgICAgICAgICB9IGNhdGNoKGUpIHt9CiAgICAgICAgfQogICAgfSk7Cgp9IGVsc2UgewogICAgc2VuZCgnW1dBUk5dIHdpbmluZXQuZGxsIGNodWEgbG9hZCAtIFdpbkhUVFAgZmFsbGJhY2sgYWN0aXZlJyk7Cn0KCi8vID09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09Ci8vICAzLiBXSU5IVFRQIEhPT0tTIChiYWNrdXApCi8vID09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09CnZhciB3aCA9IFByb2Nlc3MuZmluZE1vZHVsZUJ5TmFtZSgnd2luaHR0cC5kbGwnKTsKaWYgKHdoKSB7CiAgICB0cnlIb29rKCd3aW5odHRwLmRsbCcsICdXaW5IdHRwT3BlblJlcXVlc3QnLCB7CiAgICAgICAgb25FbnRlcjogZnVuY3Rpb24oYXJncykgewogICAgICAgICAgICB0cnkgeyB0aGlzLnBhdGggPSBhcmdzWzJdLmlzTnVsbCgpID8gJycgOiBhcmdzWzJdLnJlYWRVdGYxNlN0cmluZygpOyB9IGNhdGNoKGUpIHt9CiAgICAgICAgfSwKICAgICAgICBvbkxlYXZlOiBmdW5jdGlvbihyZXR2YWwpIHsKICAgICAgICAgICAgaWYgKHRoaXMucGF0aCAmJiAhcmV0dmFsLmlzTnVsbCgpKSB7CiAgICAgICAgICAgICAgICB2YXIgaCA9IHJldHZhbC50b1N0cmluZygpOwogICAgICAgICAgICAgICAgcmVxVXJsc1snd2gnICsgaF0gPSB0aGlzLnBhdGg7CiAgICAgICAgICAgICAgICByZXFPZmZzZXRzWyd3aCcgKyBoXSA9IDA7CiAgICAgICAgICAgICAgICBzZW5kKCdbQllQQVNTLVdIXSBXSFRUUF9PUEVOOiAnICsgdGhpcy5wYXRoKTsKICAgICAgICAgICAgfQogICAgICAgIH0KICAgIH0pOwogICAgdHJ5SG9vaygnd2luaHR0cC5kbGwnLCAnV2luSHR0cFNlbmRSZXF1ZXN0JywgewogICAgICAgIG9uTGVhdmU6IGZ1bmN0aW9uKHJldHZhbCkgeyByZXR2YWwucmVwbGFjZShwdHIoMSkpOyB9CiAgICB9KTsKICAgIHRyeUhvb2soJ3dpbmh0dHAuZGxsJywgJ1dpbkh0dHBSZWFkRGF0YScsIHsKICAgICAgICBvbkVudGVyOiBmdW5jdGlvbihhcmdzKSB7CiAgICAgICAgICAgIHRoaXMuaGFuZGxlICAgICA9IGFyZ3NbMF0udG9TdHJpbmcoKTsKICAgICAgICAgICAgdGhpcy5idWYgICAgICAgID0gYXJnc1sxXTsKICAgICAgICAgICAgdGhpcy5idWZTaXplICAgID0gYXJnc1syXS50b0ludDMyKCk7CiAgICAgICAgICAgIHRoaXMucEJ5dGVzUmVhZCA9IGFyZ3NbM107CiAgICAgICAgICAgIHRoaXMuc2F2ZWRVcmwgICA9IHJlcVVybHNbJ3doJyArIHRoaXMuaGFuZGxlXSB8fCAnJzsKICAgICAgICB9LAogICAgICAgIG9uTGVhdmU6IGZ1bmN0aW9uKHJldHZhbCkgewogICAgICAgICAgICB0cnkgewogICAgICAgICAgICAgICAgdmFyIHVybCA9IHRoaXMuc2F2ZWRVcmw7CiAgICAgICAgICAgICAgICBpZiAoIWlzTmlnaHRtYXJlKHVybCkpIHJldHVybjsKICAgICAgICAgICAgICAgIAogICAgICAgICAgICAgICAgdmFyIGVwID0gZ2V0RW5kcG9pbnQodXJsKTsKICAgICAgICAgICAgICAgIHZhciBsb2dJZCA9ICd3aCcgKyB0aGlzLmhhbmRsZTsKICAgICAgICAgICAgICAgIAogICAgICAgICAgICAgICAgaWYgKGVwID09PSAnZG93bmxvYWQnKSB7CiAgICAgICAgICAgICAgICAgICAgdGhpcy5wQnl0ZXNSZWFkLndyaXRlVTMyKDApOyAvLyBFT0YKICAgICAgICAgICAgICAgICAgICByZXR2YWwucmVwbGFjZShwdHIoMSkpOwogICAgICAgICAgICAgICAgICAgIGlmIChyZXFPZmZzZXRzW2xvZ0lkXSA9PT0gMCkgewogICAgICAgICAgICAgICAgICAgICAgICBzZW5kKCdbQllQQVNTLVdIXSAnICsgdXJsICsgJyAtPiBFT0YnKTsKICAgICAgICAgICAgICAgICAgICAgICAgcmVxT2Zmc2V0c1tsb2dJZF0gPSAxOwogICAgICAgICAgICAgICAgICAgIH0KICAgICAgICAgICAgICAgICAgICByZXR1cm47CiAgICAgICAgICAgICAgICB9CiAgICAgICAgICAgICAgICAKICAgICAgICAgICAgICAgIHZhciBmYWtlQ2FjaGUgPSBmYWtlQ2FjaGVGb3IoZXAsIHVybCk7CiAgICAgICAgICAgICAgICBpZiAoZmFrZUNhY2hlKSB7CiAgICAgICAgICAgICAgICAgICAgaWYgKGVwICE9PSAnc2NyaXB0cycgJiYgZXAgIT09ICdkb3dubG9hZCcpIHsKICAgICAgICAgICAgICAgICAgICAgICAgdmFyIGh3aWRNYXRjaCA9IHVybC5tYXRjaCgvaHdpZD0oW14mXSspLyk7CiAgICAgICAgICAgICAgICAgICAgICAgIHZhciByZXFId2lkID0gKGh3aWRNYXRjaCAmJiBod2lkTWF0Y2hbMV0pID8gaHdpZE1hdGNoWzFdIDogIjQ3YjAxMTQyLWJmNjUtNDIzMi05YjlkLWI3YmI0Zjc1ZGU4OCI7CiAgICAgICAgICAgICAgICAgICAgICAgIHZhciBGQUtFX0FVVEggPSAneyJzdGF0dXMiOjIwMCwibWludXRlcyI6OTk5OTksInNlY3JldCI6ImJiYmJiYmIiLCJtZXNzYWdlIjoiQUxJVkUiLCJ2ZXJzaW9uIjotMSwiaHdpZCI6IicgKyByZXFId2lkICsgJyJ9JzsKICAgICAgICAgICAgICAgICAgICAgICAgdGhpcy5idWYud3JpdGVVdGY4U3RyaW5nKEZBS0VfQVVUSCk7CiAgICAgICAgICAgICAgICAgICAgICAgIHRoaXMucEJ5dGVzUmVhZC53cml0ZVUzMihGQUtFX0FVVEgubGVuZ3RoKTsKICAgICAgICAgICAgICAgICAgICAgICAgCiAgICAgICAgICAgICAgICAgICAgICAgIHZhciByZE5vdyA9IHJlcU9mZnNldHNbbG9nSWQgKyAiX0FVVEhfUkQiXTsKICAgICAgICAgICAgICAgICAgICAgICAgaWYgKHJkTm93KSB7CiAgICAgICAgICAgICAgICAgICAgICAgICAgICAgdGhpcy5wQnl0ZXNSZWFkLndyaXRlVTMyKDApOwogICAgICAgICAgICAgICAgICAgICAgICB9IGVsc2UgewogICAgICAgICAgICAgICAgICAgICAgICAgICAgIHJlcU9mZnNldHNbbG9nSWQgKyAiX0FVVEhfUkQiXSA9IHRydWU7CiAgICAgICAgICAgICAgICAgICAgICAgIH0KCiAgICAgICAgICAgICAgICAgICAgICAgIHJldHZhbC5yZXBsYWNlKHB0cigxKSk7CiAgICAgICAgICAgICAgICAgICAgICAgIHJldHVybjsKICAgICAgICAgICAgICAgICAgICB9CgogICAgICAgICAgICAgICAgICAgIHZhciBvZmZzZXQgPSByZXFPZmZzZXRzW2xvZ0lkXSB8fCAwOwogICAgICAgICAgICAgICAgICAgIHZhciBieXRlc0xlZnQgPSBmYWtlQ2FjaGUubGVuIC0gb2Zmc2V0OwogICAgICAgICAgICAgICAgICAgIAogICAgICAgICAgICAgICAgICAgIGlmIChieXRlc0xlZnQgPD0gMCkgewogICAgICAgICAgICAgICAgICAgICAgICB0aGlzLnBCeXRlc1JlYWQud3JpdGVVMzIoMCk7IC8vIEVPRgogICAgICAgICAgICAgICAgICAgICAgICByZXR2YWwucmVwbGFjZShwdHIoMSkpOwogICAgICAgICAgICAgICAgICAgICAgICByZXR1cm47CiAgICAgICAgICAgICAgICAgICAgfQogICAgICAgICAgICAgICAgICAgIAogICAgICAgICAgICAgICAgICAgIHZhciB0b0NvcHkgPSBNYXRoLm1pbihieXRlc0xlZnQsIHRoaXMuYnVmU2l6ZSk7CiAgICAgICAgICAgICAgICAgICAgdmFyIHNyY1B0ciA9IGZha2VDYWNoZS5wdHIuYWRkKG9mZnNldCk7CiAgICAgICAgICAgICAgICAgICAgTWVtb3J5LmNvcHkodGhpcy5idWYsIHNyY1B0ciwgdG9Db3B5KTsKICAgICAgICAgICAgICAgICAgICAKICAgICAgICAgICAgICAgICAgICBpZiAob2Zmc2V0ICsgdG9Db3B5ID09PSBmYWtlQ2FjaGUubGVuICYmIHRvQ29weSA8IHRoaXMuYnVmU2l6ZSkgewogICAgICAgICAgICAgICAgICAgICAgICAgdHJ5IHsgdGhpcy5idWYuYWRkKHRvQ29weSkud3JpdGVVOCgwKTsgfSBjYXRjaChlMykge30KICAgICAgICAgICAgICAgICAgICB9CiAgICAgICAgICAgICAgICAgICAgCiAgICAgICAgICAgICAgICAgICAgdGhpcy5wQnl0ZXNSZWFkLndyaXRlVTMyKHRvQ29weSk7CiAgICAgICAgICAgICAgICAgICAgcmVxT2Zmc2V0c1tsb2dJZF0gPSBvZmZzZXQgKyB0b0NvcHk7CiAgICAgICAgICAgICAgICAgICAgcmV0dmFsLnJlcGxhY2UocHRyKDEpKTsKICAgICAgICAgICAgICAgIH0KICAgICAgICAgICAgfSBjYXRjaChlKSB7fQogICAgICAgIH0KICAgIH0pOwp9CgovLyA9PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PQovLyAgNC4gVVJMTU9OCi8vID09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09CnRyeSB7CiAgICB2YXIgdXJsbW9uID0gUHJvY2Vzcy5maW5kTW9kdWxlQnlOYW1lKCd1cmxtb24uZGxsJyk7CiAgICBpZiAoIXVybG1vbikgeyB0cnkgeyBNb2R1bGUubG9hZCgndXJsbW9uLmRsbCcpOyB1cmxtb24gPSBQcm9jZXNzLmZpbmRNb2R1bGVCeU5hbWUoJ3VybG1vbi5kbGwnKTsgfSBjYXRjaChlKSB7fSB9CiAgICBpZiAodXJsbW9uKSB7CiAgICAgICAgWydVUkxEb3dubG9hZFRvRmlsZUEnLCAnVVJMRG93bmxvYWRUb0ZpbGVXJ10uZm9yRWFjaChmdW5jdGlvbihmbikgewogICAgICAgICAgICB0cnkgewogICAgICAgICAgICAgICAgSW50ZXJjZXB0b3IuYXR0YWNoKHVybG1vbi5nZXRFeHBvcnRCeU5hbWUoZm4pLCB7CiAgICAgICAgICAgICAgICAgICAgb25MZWF2ZTogZnVuY3Rpb24ocmV0dmFsKSB7IHJldHZhbC5yZXBsYWNlKHB0cigwKSk7IH0KICAgICAgICAgICAgICAgIH0pOwogICAgICAgICAgICAgICAgc2VuZCgnW0hPT0tdICcgKyBmbiArICcgT0snKTsKICAgICAgICAgICAgfSBjYXRjaChlKSB7fQogICAgICAgIH0pOwogICAgfQp9IGNhdGNoKGUpIHt9CgovLyA9PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PQovLyAgNS4gQU5USS1ERUJVRwovLyA9PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PQp0cnlIb29rKCdrZXJuZWwzMi5kbGwnLCAnSXNEZWJ1Z2dlclByZXNlbnQnLCB7CiAgICBvbkxlYXZlOiBmdW5jdGlvbihyZXR2YWwpIHsgcmV0dmFsLnJlcGxhY2UocHRyKDApKTsgfQp9KTsKdHJ5SG9vaygnbnRkbGwuZGxsJywgJ050UXVlcnlJbmZvcm1hdGlvblByb2Nlc3MnLCB7CiAgICBvbkVudGVyOiBmdW5jdGlvbihhcmdzKSB7IHRoaXMuY2xzID0gYXJnc1sxXS50b0ludDMyKCk7IHRoaXMuYnVmID0gYXJnc1syXTsgfSwKICAgIG9uTGVhdmU6IGZ1bmN0aW9uKHJldHZhbCkgeyBpZiAodGhpcy5jbHMgPT09IDcpIHsgdHJ5IHsgdGhpcy5idWYud3JpdGVVMzIoMCk7IH0gY2F0Y2goZSkge30gfSB9Cn0pOwoKLy8gPT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT0KLy8gIDYuIEVYSVQgQkxPQ0tJTkcgKDQgbG9wIGJhbyB2ZSkKLy8gPT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT0KCi8vIFRlcm1pbmF0ZVByb2Nlc3M6IG51bGwgaGFuZGxlICsgZmFrZSByZXR1cm4gVFJVRQp0cnlIb29rKCdrZXJuZWwzMi5kbGwnLCAnVGVybWluYXRlUHJvY2VzcycsIHsKICAgIG9uRW50ZXI6IGZ1bmN0aW9uKGFyZ3MpIHsKICAgICAgICBzZW5kKCdbQkxPQ0tdIFRlcm1pbmF0ZVByb2Nlc3MgY29kZT0nICsgYXJnc1sxXS50b0ludDMyKCkpOwogICAgICAgIGFyZ3NbMF0gPSBwdHIoMCk7CiAgICB9LAogICAgb25MZWF2ZTogZnVuY3Rpb24ocmV0dmFsKSB7IHJldHZhbC5yZXBsYWNlKHB0cigxKSk7IH0KfSk7CgovLyBFeGl0UHJvY2VzczogQmxvY2sgdGhyZWFkCnRyeUhvb2soJ2tlcm5lbDMyLmRsbCcsICdFeGl0UHJvY2VzcycsIHsKICAgIG9uRW50ZXI6IGZ1bmN0aW9uKGFyZ3MpIHsKICAgICAgICBzZW5kKCdbQkxPQ0tdIEV4aXRQcm9jZXNzKCcgKyBhcmdzWzBdLnRvSW50MzIoKSArICcpIC0+IE5PUCcpOwogICAgICAgIFRocmVhZC5zbGVlcCg5OTk5OTk5KTsKICAgIH0KfSk7CgovLyBSdGxFeGl0VXNlclByb2Nlc3M6IEJsb2NrIHRocmVhZAp0cnlIb29rKCdudGRsbC5kbGwnLCAnUnRsRXhpdFVzZXJQcm9jZXNzJywgewogICAgb25FbnRlcjogZnVuY3Rpb24oYXJncykgewogICAgICAgIHNlbmQoJ1tCTE9DS10gUnRsRXhpdFVzZXJQcm9jZXNzKCcgKyBhcmdzWzBdLnRvSW50MzIoKSArICcpIC0+IE5PUCcpOwogICAgICAgIFRocmVhZC5zbGVlcCg5OTk5OTk5KTsKICAgIH0KfSk7CgovLyBOdFRlcm1pbmF0ZVByb2Nlc3M6IG51bGwgaGFuZGxlCnRyeUhvb2soJ250ZGxsLmRsbCcsICdOdFRlcm1pbmF0ZVByb2Nlc3MnLCB7CiAgICBvbkVudGVyOiBmdW5jdGlvbihhcmdzKSB7CiAgICAgICAgc2VuZCgnW0JMT0NLXSBOdFRlcm1pbmF0ZVByb2Nlc3MnKTsKICAgICAgICBhcmdzWzBdID0gcHRyKDApOwogICAgfQp9KTsKCnNlbmQoJ1sqXSA9PT0gVjYgQUxMIEhPT0tTIE9LID09PSBNbyBnYW1lIExBTywgQk9UIERBIFNBTiBTQU5HIScpOwo="

import urllib.request
import urllib.error

# Cấu hình Firebase Realtime Database
FIREBASE_URL = "https://auto-lw-default-rtdb.firebaseio.com/keys.json"

# Cấu trúc lưu trữ in-memory để theo dõi các thiết bị đăng nhập và Nhật ký thời gian thực
LIVE_LOGS = [] # Chứa các phần tử dict: {"time": "...", "key": "...", "hwid": "...", "type": "new"|"old", "message": "..."}
KEY_HWIDS = {} # key -> list of hwids

def load_keys():
    try:
        req = urllib.request.Request(FIREBASE_URL)
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))
            # Firebase trả về null nếu đường dẫn chưa có dữ liệu
            if data is None:
                return {"KEYS": {}}
            return data
    except Exception as e:
        print(f"[!] Lỗi khi tải keys từ Firebase: {e}")
        return {"KEYS": {}}

def save_keys(keys_data):
    try:
        data_bytes = json.dumps(keys_data).encode('utf-8')
        # Dùng method PUT để ghi đè dữ liệu lên node keys.json
        req = urllib.request.Request(FIREBASE_URL, data=data_bytes, method='PUT')
        req.add_header('Content-Type', 'application/json')
        with urllib.request.urlopen(req, timeout=10) as response:
            response.read() # Đọc response để đảm bảo request hoàn tất
        return True
    except Exception as e:
        print(f"[!] Lỗi khi lưu file keys.json lên Firebase: {e}")
        return False

# Dữ liệu HTML / CSS / JS cho trang Đăng Nhập Quản trị
LOGIN_HTML = """<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GG STUDIO - Đăng Nhập Quản Trị</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        :root {
            --bg-color: #07090e;
            --primary: #06b6d4;
            --primary-glow: rgba(6, 182, 212, 0.2);
            --card-bg: rgba(13, 18, 30, 0.7);
            --card-border: rgba(255, 255, 255, 0.04);
        }
        body {
            background-color: var(--bg-color);
            background-image: radial-gradient(circle at 50% 50%, #151030 0%, var(--bg-color) 70%);
            color: #fff;
            font-family: 'Outfit', sans-serif;
            display: flex;
            align-items: center;
            justify-content: center;
            height: 100vh;
            margin: 0;
            overflow: hidden;
        }
        .login-card {
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            backdrop-filter: blur(12px);
            border-radius: 16px;
            padding: 2.5rem;
            width: 380px;
            max-width: 90%;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5), 0 0 40px rgba(6, 182, 212, 0.05);
            text-align: center;
        }
        .logo-icon {
            font-size: 3rem;
            background: linear-gradient(135deg, var(--primary), #a855f7);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 1rem;
        }
        h2 {
            margin: 0 0 0.5rem 0;
            font-weight: 700;
            font-size: 1.5rem;
        }
        p {
            color: #9ca3af;
            font-size: 0.9rem;
            margin-bottom: 2rem;
        }
        .input-group {
            position: relative;
            margin-bottom: 1.5rem;
            text-align: left;
        }
        input {
            width: 100%;
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid var(--card-border);
            border-radius: 8px;
            padding: 0.75rem 1rem 0.75rem 2.5rem;
            color: #fff;
            font-size: 0.9rem;
            box-sizing: border-box;
        }
        input:focus {
            outline: none;
            border-color: var(--primary);
            box-shadow: 0 0 0 3px var(--primary-glow);
        }
        .input-group i {
            position: absolute;
            left: 1rem;
            top: 50%;
            transform: translateY(-50%);
            color: #9ca3af;
        }
        .btn {
            background: linear-gradient(135deg, var(--primary), #a855f7);
            color: white;
            border: none;
            border-radius: 8px;
            padding: 0.8rem;
            width: 100%;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px var(--primary-glow);
        }
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(6, 182, 212, 0.4);
        }
        .error-msg {
            color: #ef4444;
            font-size: 0.85rem;
            margin-top: 1rem;
            display: none;
        }
    </style>
</head>
<body>
    <div class="login-card">
        <div class="logo-icon"><i class="fa-solid fa-shield-halved"></i></div>
        <h2>GG STUDIO</h2>
        <p>Hệ thống Quản trị Mã kích hoạt Pro</p>
        <form method="POST" action="/login">
            <div class="input-group">
                <i class="fa-solid fa-lock"></i>
                <input type="password" name="password" placeholder="Nhập Mật khẩu Quản trị" required>
            </div>
            <button type="submit" class="btn">Đăng Nhập <i class="fa-solid fa-arrow-right-to-bracket"></i></button>
            <div id="error" class="error-msg">Mật khẩu không chính xác!</div>
        </form>
    </div>
    <script>
        if (window.location.search.includes('error')) {
            document.getElementById('error').style.display = 'block';
        }
    </script>
</body>
</html>"""

# Dữ liệu HTML / CSS / JS của Dashboard Quản Trị Cao Cấp
ADMIN_HTML = """<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GG STUDIO - Key Manager Pro</title>
    <!-- Google Fonts Outfit & Inter -->
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <!-- FontAwesome Icons -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        :root {
            --bg-color: #07090e;
            --card-bg: rgba(13, 18, 30, 0.7);
            --card-border: rgba(255, 255, 255, 0.04);
            --text-main: #f3f4f6;
            --text-muted: #9ca3af;
            --primary: #06b6d4;
            --primary-glow: rgba(6, 182, 212, 0.2);
            --accent: #a855f7;
            --accent-glow: rgba(168, 85, 247, 0.2);
            --success: #10b981;
            --error: #ef4444;
            --warning: #f59e0b;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: 'Inter', sans-serif;
            background-color: var(--bg-color);
            color: var(--text-main);
            min-height: 100vh;
            background-image: 
                radial-gradient(at 0% 0%, rgba(6, 182, 212, 0.08) 0px, transparent 50%),
                radial-gradient(at 100% 100%, rgba(168, 85, 247, 0.08) 0px, transparent 50%);
            padding: 2rem 1rem;
        }

        h1, h2, h3 {
            font-family: 'Outfit', sans-serif;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
        }

        /* Header */
        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 2.5rem;
            border-bottom: 1px solid var(--card-border);
            padding-bottom: 1.5rem;
        }

        .logo-section {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }

        .logo-section i {
            font-size: 2.2rem;
            background: linear-gradient(135deg, var(--primary), var(--accent));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            filter: drop-shadow(0 0 10px rgba(6, 182, 212, 0.3));
        }

        .logo-title h1 {
            font-size: 1.6rem;
            font-weight: 800;
            letter-spacing: 1px;
            background: linear-gradient(135deg, #fff, #9ca3af);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .logo-title p {
            font-size: 0.8rem;
            color: var(--text-muted);
        }

        /* Stats Cards */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2.5rem;
        }

        .stat-card {
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            backdrop-filter: blur(12px);
            border-radius: 16px;
            padding: 1.5rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            transition: all 0.3s ease;
            box-shadow: 0 4px 30px rgba(0, 0, 0, 0.25);
        }

        .stat-card:hover {
            transform: translateY(-5px);
            border-color: rgba(6, 182, 212, 0.2);
            box-shadow: 0 10px 30px rgba(6, 182, 212, 0.05);
        }

        .stat-info h3 {
            font-size: 0.9rem;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 0.5rem;
        }

        .stat-info p {
            font-size: 2rem;
            font-weight: 700;
            color: #fff;
        }

        .stat-icon {
            width: 50px;
            height: 50px;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5rem;
        }

        .stat-icon.total {
            background: var(--primary-glow);
            color: var(--primary);
        }

        .stat-icon.active {
            background: rgba(16, 185, 129, 0.1);
            color: var(--success);
        }

        .stat-icon.expired {
            background: rgba(239, 68, 68, 0.1);
            color: var(--error);
        }

        /* Two Column Layout */
        .main-grid {
            display: grid;
            grid-template-columns: 1fr;
            gap: 2rem;
        }

        @media (min-width: 900px) {
            .main-grid {
                grid-template-columns: 350px 1fr;
            }
        }

        .card {
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 16px;
            padding: 1.75rem;
            backdrop-filter: blur(12px);
            box-shadow: 0 4px 30px rgba(0, 0, 0, 0.25);
            margin-bottom: 2rem;
        }

        .card h2 {
            font-size: 1.25rem;
            font-weight: 600;
            margin-bottom: 1.5rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            color: #fff;
        }

        /* Form styling */
        .form-group {
            margin-bottom: 1.25rem;
        }

        .form-group label {
            display: block;
            font-size: 0.85rem;
            font-weight: 500;
            margin-bottom: 0.5rem;
            color: var(--text-muted);
        }

        .input-with-btn {
            display: flex;
            gap: 0.5rem;
        }

        input, select {
            width: 100%;
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid var(--card-border);
            border-radius: 8px;
            padding: 0.75rem 1rem;
            color: #fff;
            font-size: 0.9rem;
            font-family: inherit;
            transition: all 0.3s ease;
        }

        option {
            background: #161426;
            color: #fff;
        }

        input:focus, select:focus {
            outline: none;
            border-color: var(--primary);
            box-shadow: 0 0 0 3px var(--primary-glow);
        }

        .btn {
            background: linear-gradient(135deg, var(--primary), var(--accent));
            color: #fff;
            border: none;
            border-radius: 8px;
            padding: 0.75rem 1.25rem;
            font-weight: 600;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            font-family: inherit;
            transition: all 0.3s ease;
        }

        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 15px var(--primary-glow);
        }

        .btn-secondary {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--card-border);
            color: #fff;
            padding: 0.75rem;
        }

        .btn-secondary:hover {
            background: rgba(255, 255, 255, 0.1);
            box-shadow: none;
        }

        .btn-danger {
            background: rgba(239, 68, 68, 0.15);
            border: 1px solid rgba(239, 68, 68, 0.3);
            color: var(--error);
            padding: 0.4rem 0.75rem;
            font-size: 0.8rem;
            border-radius: 6px;
        }

        .btn-danger:hover {
            background: var(--error);
            color: #fff;
            box-shadow: 0 4px 15px rgba(239, 68, 68, 0.3);
        }

        .btn-edit {
            background: rgba(6, 182, 212, 0.15);
            border: 1px solid rgba(6, 182, 212, 0.3);
            color: var(--primary);
            padding: 0.4rem 0.75rem;
            font-size: 0.8rem;
            border-radius: 6px;
            cursor: pointer;
            margin-right: 0.5rem;
            transition: all 0.3s ease;
            font-weight: 600;
        }

        .btn-edit:hover {
            background: var(--primary);
            color: #fff;
            box-shadow: 0 4px 15px var(--primary-glow);
        }

        /* Key List Table */
        .table-container {
            width: 100%;
            overflow-x: auto;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            text-align: left;
        }

        th {
            padding: 1rem;
            font-size: 0.85rem;
            font-weight: 600;
            color: var(--text-muted);
            border-bottom: 1px solid var(--card-border);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        td {
            padding: 1.2rem 1rem;
            font-size: 0.9rem;
            border-bottom: 1px solid rgba(255, 255, 255, 0.02);
            color: var(--text-main);
        }

        tr:hover td {
            background: rgba(255, 255, 255, 0.01);
        }

        .key-text {
            font-family: monospace;
            font-weight: 600;
            color: #fff;
            background: rgba(255, 255, 255, 0.03);
            padding: 0.25rem 0.5rem;
            border-radius: 4px;
            font-size: 0.95rem;
        }

        .badge {
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            padding: 0.25rem 0.6rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 600;
        }

        .badge-success {
            background: rgba(16, 185, 129, 0.1);
            color: var(--success);
        }

        .badge-error {
            background: rgba(239, 68, 68, 0.1);
            color: var(--error);
        }

        .badge-warning {
            background: rgba(245, 158, 11, 0.1);
            color: var(--warning);
        }

        .badge i {
            font-size: 0.5rem;
        }

        .pulse-dot {
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background-color: currentColor;
            box-shadow: 0 0 8px currentColor;
            display: inline-block;
        }

        .pulse-dot.pulse {
            animation: pulse-animation 1.5s infinite;
        }

        @keyframes pulse-animation {
            0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
            70% { transform: scale(1); box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
            100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
        }

        /* Notifications */
        .toast {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            padding: 1rem 1.5rem;
            border-radius: 10px;
            display: flex;
            align-items: center;
            gap: 0.75rem;
            backdrop-filter: blur(10px);
            transform: translateY(100px);
            opacity: 0;
            transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            z-index: 1000;
        }

        .toast.show {
            transform: translateY(0);
            opacity: 1;
        }

        .toast-success i { color: var(--success); }
        .toast-error i { color: var(--error); }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="logo-section">
                <i class="fa-solid fa-server"></i>
                <div class="logo-title">
                    <h1>GG STUDIO</h1>
                    <p>Key Management Center Pro</p>
                </div>
            </div>
            <div class="header-info">
                <span class="badge badge-success"><i class="pulse-dot pulse"></i> Đang hoạt động</span>
            </div>
        </header>

        <!-- Stats Section -->
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-info">
                    <h3>Tổng Số Mã</h3>
                    <p id="stat-total">0</p>
                </div>
                <div class="stat-icon total"><i class="fa-solid fa-key"></i></div>
            </div>
            <div class="stat-card">
                <div class="stat-info">
                    <h3>Đang Hoạt Động</h3>
                    <p id="stat-active" style="color: var(--success);">0</p>
                </div>
                <div class="stat-icon active"><i class="fa-solid fa-circle-check"></i></div>
            </div>
            <div class="stat-card">
                <div class="stat-info">
                    <h3>Đã Hết Hạn</h3>
                    <p id="stat-expired" style="color: var(--error);">0</p>
                </div>
                <div class="stat-icon expired"><i class="fa-solid fa-circle-xmark"></i></div>
            </div>
        </div>

        <!-- Main Layout -->
        <div class="main-grid">
            <!-- Left Side: Create Key Form -->
            <div class="sidebar">
                <div class="card">
                    <h2><i class="fa-solid fa-plus-circle"></i> Tạo Mã Kích Hoạt</h2>
                    <form id="create-key-form">
                        <div class="form-group">
                            <label for="key-name">Mã Kích Hoạt (Key)</label>
                            <div class="input-with-btn">
                                <input type="text" id="key-name" placeholder="Ví dụ: DUNGHAN-XXXXXX" required>
                                <button type="button" class="btn btn-secondary" onclick="generateKey()" title="Tự động tạo Key ngẫu nhiên">
                                    <i class="fa-solid fa-dice"></i>
                                </button>
                            </div>
                        </div>

                        <div class="form-group">
                            <label for="expiry-type">Thời Hạn Sử Dụng</label>
                            <select id="expiry-type" onchange="toggleCustomDate()">
                                <option value="1">Thử nghiệm 1 ngày (Trial)</option>
                                <option value="3">3 ngày</option>
                                <option value="7">7 ngày (1 tuần)</option>
                                <option value="15">15 ngày (Nửa tháng)</option>
                                <option value="30">30 ngày (1 tháng)</option>
                                <option value="90">90 ngày (3 tháng / Quý)</option>
                                <option value="180">180 ngày (6 tháng / Nửa năm)</option>
                                <option value="365">365 ngày (1 năm / Thường niên)</option>
                                <option value="forever">Vĩnh viễn (Lifetime)</option>
                                <option value="custom">Tùy chọn ngày...</option>
                            </select>
                        </div>

                        <div class="form-group" id="custom-date-group" style="display: none;">
                            <label for="custom-date">Chọn Ngày Hết Hạn</label>
                            <input type="date" id="custom-date">
                        </div>

                        <button type="submit" class="btn" style="width: 100%; margin-top: 1rem;">
                            <i class="fa-solid fa-bolt"></i> Tạo Mới & Lưu Hệ Thống
                        </button>
                    </form>
                </div>
            </div>

            <!-- Right Side: Key Table List -->
            <div class="content">
                <div class="card" style="min-height: 480px;">
                    <h2><i class="fa-solid fa-list"></i> Danh Sách Mã Kích Hoạt</h2>
                    <div class="table-container">
                        <table>
                            <thead>
                                <tr>
                                    <th>Mã Key</th>
                                    <th>Ngày Hết Hạn</th>
                                    <th>Thời Hạn Còn</th>
                                    <th>Thiết Bị (HWID)</th>
                                    <th>Trạng Thái</th>
                                    <th style="text-align: right;">Thao Tác</th>
                                </tr>
                            </thead>
                            <tbody id="keys-tbody">
                                <!-- Tải động danh sách qua JS -->
                            </tbody>
                        </table>
                    </div>
                </div>

                <!-- Real-time Live Log Monitor -->
                <div class="card">
                    <h2><i class="fa-solid fa-desktop" style="color: var(--primary);"></i> GIÁM SÁT THỜI GIAN THỰC (LIVE LOG MONITOR)</h2>
                    <div style="max-height: 250px; overflow-y: auto; background: rgba(0, 0, 0, 0.35); border: 1px solid var(--card-border); border-radius: 10px; padding: 1.25rem; font-family: 'Consolas', monospace; font-size: 0.85rem; line-height: 1.6;" id="logs-container">
                        <div style="color: var(--text-muted);">Đang kết nối cổng giám sát...</div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- Beautiful Neon Glassmorphism Extend Key Modal -->
    <div id="extend-modal" style="display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background: rgba(10, 8, 20, 0.75); backdrop-filter: blur(8px); align-items: center; justify-content: center; opacity: 0; transition: opacity 0.3s ease; pointer-events: none;">
        <div class="card" style="width: 420px; max-width: 90%; border: 1px solid var(--primary-glow); box-shadow: 0 8px 32px var(--primary-glow); transform: scale(0.9); transition: transform 0.3s ease; padding: 2rem;">
            <h2 style="margin-top: 0; color: var(--primary); display: flex; align-items: center; gap: 0.5rem; border-bottom: 1px solid var(--card-border); padding-bottom: 0.75rem;">
                <i class="fa-solid fa-calendar-days"></i> Gia Hạn Bản Quyền
            </h2>
            <p style="color: #9ca3af; font-size: 0.9rem; margin-bottom: 1.5rem; margin-top: 1rem;">
                Đang gia hạn cho mã Key: <strong id="extend-key-name" style="color: var(--primary); font-family: monospace; font-size: 1.1rem;"></strong>
            </p>
            
            <div class="form-group" style="margin-bottom: 1.5rem;">
                <label style="font-weight: 600; margin-bottom: 0.5rem; display: block;">Chọn nhanh hạn dùng mới:</label>
                <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.5rem; margin-top: 0.5rem;">
                    <button type="button" class="btn btn-secondary" onclick="setExtendPreset(1)" style="padding: 0.5rem; font-size: 0.8rem; border-radius: 6px;">+1 Ngày</button>
                    <button type="button" class="btn btn-secondary" onclick="setExtendPreset(7)" style="padding: 0.5rem; font-size: 0.8rem; border-radius: 6px;">+7 Ngày</button>
                    <button type="button" class="btn btn-secondary" onclick="setExtendPreset(30)" style="padding: 0.5rem; font-size: 0.8rem; border-radius: 6px;">+30 Ngày</button>
                    <button type="button" class="btn btn-secondary" onclick="setExtendPreset(90)" style="padding: 0.5rem; font-size: 0.8rem; border-radius: 6px;">+90 Ngày</button>
                    <button type="button" class="btn btn-secondary" onclick="setExtendPreset(365)" style="padding: 0.5rem; font-size: 0.8rem; border-radius: 6px;">+1 Năm</button>
                    <button type="button" class="btn btn-secondary" onclick="setExtendPreset('forever')" style="padding: 0.5rem; font-size: 0.8rem; border-radius: 6px; border-color: var(--warning); color: var(--warning); background: rgba(245, 158, 11, 0.05);">Vĩnh viễn</button>
                </div>
            </div>
            
            <div class="form-group">
                <label for="extend-custom-date" style="font-weight: 600; margin-bottom: 0.5rem; display: block;">Hoặc chọn ngày cụ thể:</label>
                <input type="date" id="extend-custom-date" style="width: 100%; padding: 0.75rem; border-radius: 8px; background: rgba(255, 255, 255, 0.05); border: 1px solid var(--card-border); color: #fff;">
            </div>
            
            <div style="display: flex; justify-content: flex-end; gap: 0.75rem; margin-top: 2rem;">
                <button class="btn btn-secondary" onclick="closeExtendModal()" style="padding: 0.5rem 1.25rem; border-radius: 8px; cursor: pointer;">Hủy</button>
                <button class="btn" onclick="submitExtend()" style="padding: 0.5rem 1.5rem; border-radius: 8px; cursor: pointer;">
                    <i class="fa-solid fa-check"></i> Xác Nhận
                </button>
            </div>
        </div>
    </div>

    <!-- Toast Notification -->
    <div id="toast" class="toast">
        <i id="toast-icon" class="fa-solid"></i>
        <span id="toast-message">Thông báo hệ thống</span>
    </div>

    <script>
        // Helper: Lấy chuỗi định dạng YYYY-MM-DD theo múi giờ địa phương (Việt Nam)
        function getLocalDateString(d) {
            const tzOffset = d.getTimezoneOffset() * 60000;
            return new Date(d.getTime() - tzOffset).toISOString().split('T')[0];
        }

        // Tự động tạo mã ngẫu nhiên và theo dõi real-time khi load trang
        window.onload = function() {
            generateKey();
            fetchKeys();
            fetchLogs();
            
            // Tự động đồng bộ danh sách Key và Nhật ký thời gian thực sau mỗi 3 giây
            setInterval(() => {
                fetchKeys();
                fetchLogs();
            }, 3000);
        };

        async function fetchLogs() {
            try {
                const res = await fetch('/api/logs');
                const data = await res.json();
                const container = document.getElementById('logs-container');
                if (data.length === 0) {
                    container.innerHTML = `<div style="color: var(--text-muted);">Đang chờ kết nối hoạt động từ Bot...</div>`;
                    return;
                }
                
                let html = '';
                data.forEach(log => {
                    let color = '#9ca3af'; // mặc định xám
                    if (log.type === 'success') color = 'var(--success)';
                    if (log.type === 'warning') color = 'var(--error)';
                    if (log.type === 'info') color = '#38bdf8'; // xanh dương
                    
                    html += `<div style="margin-bottom: 0.5rem; color: ${color}; font-weight: 500;">[${log.time}] ${log.message}</div>`;
                });
                container.innerHTML = html;
            } catch (err) {
                console.error("Lỗi khi tải nhật ký:", err);
            }
        }

        function showToast(message, isSuccess = true) {
            const toast = document.getElementById('toast');
            const icon = document.getElementById('toast-icon');
            const msgSpan = document.getElementById('toast-message');

            toast.className = 'toast show ' + (isSuccess ? 'toast-success' : 'toast-error');
            icon.className = 'fa-solid ' + (isSuccess ? 'fa-circle-check' : 'fa-circle-xmark');
            msgSpan.innerText = message;

            setTimeout(() => {
                toast.classList.remove('show');
            }, 3000);
        }

        function generateKey() {
            const prefix = "DUNGHAN-";
            const chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
            let randStr = "";
            for (let i = 0; i < 8; i++) {
                randStr += chars.charAt(Math.floor(randomDecimal() * chars.length));
            }
            document.getElementById('key-name').value = prefix + randStr;
        }

        // Tạo số ngẫu nhiên an toàn
        function randomDecimal() {
            return window.crypto.getRandomValues(new Uint32Array(1))[0] / 4294967296;
        }

        function toggleCustomDate() {
            const type = document.getElementById('expiry-type').value;
            const group = document.getElementById('custom-date-group');
            if (type === 'custom') {
                group.style.display = 'block';
                // Tự đặt ngày mặc định là ngày mai
                const tomorrow = new Date();
                tomorrow.setDate(tomorrow.getDate() + 1);
                document.getElementById('custom-date').value = getLocalDateString(tomorrow);
            } else {
                group.style.display = 'none';
            }
        }

        // Tải danh sách Key từ API
        async function fetchKeys() {
            try {
                const res = await fetch('/api/keys');
                const data = await res.json();
                renderKeys(data);
            } catch (err) {
                console.error("Lỗi khi tải dữ liệu:", err);
            }
        }

        function renderKeys(keysList) {
            const tbody = document.getElementById('keys-tbody');
            tbody.innerHTML = '';

            let total = 0;
            let active = 0;
            let expired = 0;

            if (keysList.length === 0) {
                tbody.innerHTML = `<tr><td colspan="6" style="text-align: center; color: var(--text-muted); padding: 3rem;">Chưa có mã kích hoạt nào được tạo.</td></tr>`;
            } else {
                keysList.forEach(item => {
                    total++;
                    let statusBadge = "";
                    let remainingText = "";

                    if (item.status === 'active') {
                        active++;
                        statusBadge = `<span class="badge badge-success"><i class="pulse-dot pulse"></i> Đang chạy</span>`;
                    } else if (item.status === 'expired') {
                        expired++;
                        statusBadge = `<span class="badge badge-error"><i class="pulse-dot"></i> Hết hạn</span>`;
                    } else {
                        active++;
                        statusBadge = `<span class="badge badge-warning"><i class="pulse-dot pulse"></i> Vĩnh viễn</span>`;
                    }

                    if (item.days_left === 'lifetime') {
                        remainingText = "Không giới hạn";
                    } else if (item.days_left <= 0) {
                        remainingText = "Hết hạn";
                    } else {
                        remainingText = `${item.days_left} ngày`;
                    }

                    // Tính toán trạng thái các thiết bị đã log
                    let devicesText = "";
                    if (!item.hwids || item.hwids.length === 0) {
                        devicesText = `<span class="badge" style="background: rgba(156, 163, 175, 0.1); color: var(--text-muted);"><i class="fa-solid fa-circle-question"></i> Chưa có máy</span>`;
                    } else if (item.hwids.length === 1) {
                        devicesText = `<span class="badge badge-success" title="${item.hwids[0]}"><i class="fa-solid fa-desktop"></i> 1 máy</span>`;
                    } else {
                        devicesText = `<span class="badge badge-error" style="animation: pulse-animation 1s infinite; background: rgba(239, 68, 68, 0.2); font-weight: bold; border: 1px solid var(--error);" title="${item.hwids.join(', ')}"><i class="fa-solid fa-triangle-exclamation"></i> ⚠️ ${item.hwids.length} máy!</span>`;
                    }

                    const tr = document.createElement('tr');
                    tr.innerHTML = `
                        <td><span class="key-text">${item.key}</span></td>
                        <td>${item.expiry_str}</td>
                        <td>${remainingText}</td>
                        <td>${devicesText}</td>
                        <td>${statusBadge}</td>
                        <td style="text-align: right;">
                            <button class="btn-edit" onclick="openExtendModal('${item.key}', '${item.expiry_str}')">
                                <i class="fa-solid fa-calendar-days"></i> Gia hạn
                            </button>
                            <button class="btn-danger" onclick="deleteKey('${item.key}')">
                                <i class="fa-solid fa-trash"></i> Xóa
                            </button>
                        </td>
                    `;
                    tbody.appendChild(tr);
                });
            }

            // Cập nhật stats
            document.getElementById('stat-total').innerText = total;
            document.getElementById('stat-active').innerText = active;
            document.getElementById('stat-expired').innerText = expired;
        }

        // Tạo Key mới qua API
        document.getElementById('create-key-form').onsubmit = async function(e) {
            e.preventDefault();
            const key = document.getElementById('key-name').value.trim();
            const type = document.getElementById('expiry-type').value;
            let expiry = "";

            if (type === 'forever') {
                expiry = "forever";
            } else if (type === 'custom') {
                expiry = document.getElementById('custom-date').value;
            } else {
                const days = parseInt(type);
                const date = new Date();
                date.setDate(date.getDate() + days);
                expiry = getLocalDateString(date);
            }

            try {
                const res = await fetch('/api/keys', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ key, expiry })
                });
                const result = await res.json();
                if (result.success) {
                    showToast("Đã tạo mới và lưu Key thành công!");
                    generateKey();
                    fetchKeys();
                } else {
                    showToast("Lỗi: " + result.message, false);
                }
            } catch (err) {
                showToast("Lỗi mạng, vui lòng thử lại!", false);
            }
        };

        // Quản lý Modal Gia hạn (Không dùng prompt nữa)
        let activeExtendKey = "";

        function openExtendModal(keyName, currentExpiry) {
            activeExtendKey = keyName;
            document.getElementById('extend-key-name').innerText = keyName;
            
            const dateInput = document.getElementById('extend-custom-date');
            if (currentExpiry && currentExpiry !== "Vĩnh viễn" && currentExpiry !== "Không giới hạn") {
                dateInput.value = currentExpiry;
            } else {
                // Mặc định là ngày mai
                const tomorrow = new Date();
                tomorrow.setDate(tomorrow.getDate() + 1);
                dateInput.value = getLocalDateString(tomorrow);
            }
            
            const modal = document.getElementById('extend-modal');
            modal.style.display = 'flex';
            // Force reflow
            modal.offsetHeight;
            modal.style.opacity = '1';
            modal.style.pointerEvents = 'auto';
            modal.querySelector('.card').style.transform = 'scale(1)';
        }

        function closeExtendModal() {
            const modal = document.getElementById('extend-modal');
            modal.style.opacity = '0';
            modal.style.pointerEvents = 'none';
            modal.querySelector('.card').style.transform = 'scale(0.9)';
            setTimeout(() => {
                modal.style.display = 'none';
            }, 300);
        }

        function setExtendPreset(preset) {
            const dateInput = document.getElementById('extend-custom-date');
            if (preset === 'forever') {
                dateInput.value = ""; // Dùng làm cờ báo vĩnh viễn
                showToast("Đã chọn thời hạn Vĩnh Viễn!", true);
            } else {
                const days = parseInt(preset);
                const date = new Date();
                date.setDate(date.getDate() + days);
                dateInput.value = getLocalDateString(date);
                showToast(`Đã chọn cộng thêm ${days} ngày!`, true);
            }
        }

        async function submitExtend() {
            if (!activeExtendKey) return;
            
            const dateInput = document.getElementById('extend-custom-date').value;
            let expiryVal = dateInput.trim();
            if (!expiryVal) {
                // Nếu để trống sau khi click Vĩnh viễn
                expiryVal = "forever";
            }
            
            try {
                const res = await fetch('/api/keys', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ key: activeExtendKey, expiry: expiryVal })
                });
                const result = await res.json();
                if (result.success) {
                    showToast(`Đã gia hạn thành công mã [${activeExtendKey}]!`);
                    closeExtendModal();
                    fetchKeys();
                } else {
                    showToast("Lỗi: " + result.message, false);
                }
            } catch (err) {
                showToast("Lỗi kết nối mạng!", false);
            }
        }

        // Xóa Key
        async function deleteKey(keyName) {
            if (!confirm(`Bạn chắc chắn muốn xóa mã kích hoạt: ${keyName}?`)) return;

            try {
                const res = await fetch(`/api/keys?key=${encodeURIComponent(keyName)}`, {
                    method: 'DELETE'
                });
                const result = await res.json();
                if (result.success) {
                    showToast("Đã xóa Key thành công!");
                    fetchKeys();
                } else {
                    showToast("Lỗi khi xóa key!", false);
                }
            } catch (err) {
                showToast("Lỗi mạng, vui lòng thử lại!", false);
            }
        }
    </script>
</body>
</html>"""

class PremiumKeyServerHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Tắt in log rác ra màn hình CMD để console nhìn gọn gàng, sạch sẽ hơn
        return

    def is_authenticated(self):
        cookie_header = self.headers.get('Cookie', '')
        cookies = {}
        for cookie in cookie_header.split(';'):
            parts = cookie.strip().split('=')
            if len(parts) == 2:
                cookies[parts[0]] = parts[1]
        return cookies.get('auth') == 'dunghan_authenticated'

    def send_unauthorized(self):
        self.send_response(401)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps({"success": False, "message": "Yêu cầu đăng nhập quản trị!"}).encode('utf-8'))

    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        # Endpoint 1: Trả về file keys.json cho client BOT-LW truy vấn (Bypass Auth hoàn toàn để Bot check thoải mái)
        if path == "/keys.json":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            keys_data = load_keys()
            self.wfile.write(json.dumps(keys_data, indent=4).encode('utf-8'))
            return

        # Kiểm tra đăng nhập cho tất cả các trang quản trị và API quản trị
        if not self.is_authenticated():
            if path == "/" or path == "/admin":
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(LOGIN_HTML.encode('utf-8'))
                return
            else:
                self.send_unauthorized()
                return

        # Endpoint 2: Giao diện quản trị Admin Panel (Đã đăng nhập)
        if path == "/" or path == "/admin":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(ADMIN_HTML.encode('utf-8'))
            return

        # Endpoint 3: API lấy danh sách keys có tính toán ngày còn lại và danh sách thiết bị
        if path == "/api/keys":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            
            keys_data = load_keys()
            keys_dict = keys_data.get("KEYS", {})
            current_date = get_vn_date()
            
            response_data = []
            for k, exp in keys_dict.items():
                status = "active"
                days_left = 0
                expiry_str = str(exp)
                json_hwid = ""

                # Hỗ trợ phân tích cả định dạng cũ/mới
                if isinstance(exp, dict):
                    expiry_str = exp.get("exp", "forever")
                    json_hwid = exp.get("hwid", "")
                else:
                    val_str = str(exp).strip()
                    if "|" in val_str:
                        parts = val_str.split("|")
                        expiry_str = parts[0].strip()
                        json_hwid = parts[1].strip()
                    else:
                        expiry_str = val_str
                        json_hwid = ""

                if expiry_str.lower() in ["forever", "lifetime", "vinhvien", "vĩnh viễn"]:
                    status = "lifetime"
                    days_left = "lifetime"
                    expiry_str = "Vĩnh viễn"
                else:
                    try:
                        exp_date = datetime.datetime.strptime(expiry_str, "%Y-%m-%d").date()
                        if current_date <= exp_date:
                            days_left = (exp_date - current_date).days
                            status = "active"
                        else:
                            days_left = 0
                            status = "expired"
                    except ValueError:
                        status = "active"
                        days_left = "lifetime"

                # Hợp nhất HWID trong file và in-memory (Real-time)
                hwid_list = list(KEY_HWIDS.get(k, []))
                if json_hwid and json_hwid.upper() not in ["ANY", "NONE", ""]:
                    if json_hwid.upper() not in hwid_list:
                        hwid_list.append(json_hwid.upper())
                
                response_data.append({
                    "key": k,
                    "expiry_str": expiry_str,
                    "days_left": days_left,
                    "status": status,
                    "hwids": hwid_list
                })
            
            # Sắp xếp key hoạt động lên trên, hết hạn xuống dưới
            response_data.sort(key=lambda x: (x['status'] == 'expired', x['key']))
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
            return

        # Endpoint 4: API lấy Nhật ký đăng nhập thời gian thực (Live Monitoring logs)
        if path == "/api/logs":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(LIVE_LOGS).encode('utf-8'))
            return

        # Fallback 404
        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        # Đăng nhập hệ thống quản trị
        if path == "/login":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            params = urllib.parse.parse_qs(post_data)
            password = params.get("password", [""])[0]
            
            if password == ADMIN_PASSWORD:
                self.send_response(303)
                self.send_header("Set-Cookie", "auth=dunghan_authenticated; Path=/; Max-Age=86400; HttpOnly")
                self.send_header("Location", "/admin")
                self.end_headers()
            else:
                self.send_response(303)
                self.send_header("Location", "/admin?error=1")
                self.end_headers()
            return

        # API: Xác thực động và Tự động Khóa HWID (Bypass Auth cho Bot)
        if path == "/api/secure_login" or path == "/api/verify":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            try:
                payload = json.loads(post_data.decode('utf-8'))
                key_name = payload.get("key", "").strip()
                hwid = payload.get("hwid", "").strip()

                if not key_name or not hwid:
                    self.send_response(400)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(json.dumps({"success": False, "message": "Thieu du lieu Key hoac HWID!"}).encode('utf-8'))
                    return

                keys_data = load_keys()
                keys_dict = keys_data.get("KEYS", {})

                if key_name not in keys_dict:
                    self.send_response(404)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(json.dumps({"success": False, "message": "Ma kich hoat khong ton tai hoac da bi khoa!"}).encode('utf-8'))
                    return

                val = keys_dict[key_name]
                exp_str = ""
                bound_hwid = ""

                if isinstance(val, dict):
                    exp_str = val.get("exp", "forever")
                    bound_hwid = val.get("hwid", "")
                else:
                    val_str = str(val).strip()
                    if "|" in val_str:
                        parts = val_str.split("|")
                        exp_str = parts[0].strip()
                        bound_hwid = parts[1].strip()
                    else:
                        exp_str = val_str
                        bound_hwid = ""

                if exp_str.lower() not in ["forever", "lifetime", "vinhvien", "vĩnh viễn"]:
                    try:
                        import datetime
                        exp_date = datetime.datetime.strptime(exp_str, "%Y-%m-%d").date()
                        current_date = get_vn_date()
                        if current_date > exp_date:
                            self.send_response(400)
                            self.send_header("Content-Type", "application/json; charset=utf-8")
                            self.end_headers()
                            self.wfile.write(json.dumps({"success": False, "message": f"Ma da het han vao ngay {exp_str}!"}).encode('utf-8'))
                            return
                    except Exception:
                        pass

                now_str = get_vn_time().strftime("%H:%M:%S")
                if key_name not in KEY_HWIDS:
                    KEY_HWIDS[key_name] = []

                if bound_hwid and bound_hwid.upper() not in ["ANY", "NONE", ""]:
                    for h_part in bound_hwid.split(","):
                        h_part = h_part.strip().upper()
                        if h_part and h_part not in KEY_HWIDS[key_name]:
                            KEY_HWIDS[key_name].append(h_part)
                            
                is_new_device = False
                if bound_hwid and bound_hwid.upper() not in ["ANY", "NONE", ""]:
                    if hwid.upper() not in KEY_HWIDS[key_name]:
                        self.send_response(403)
                        self.send_header("Content-Type", "application/json; charset=utf-8")
                        self.end_headers()
                        self.wfile.write(json.dumps({"success": False, "message": "Sai HWID thiet bi! Vui long lien he Admin de reset."}).encode('utf-8'))
                        return
                else:
                    if hwid.upper() not in KEY_HWIDS[key_name]:
                        KEY_HWIDS[key_name].append(hwid.upper())
                        new_bound = ",".join(KEY_HWIDS[key_name])
                        keys_dict[key_name] = f"{exp_str}|{new_bound}"
                        save_keys({"KEYS": keys_dict})
                        is_new_device = True

                if is_new_device:
                    log_type = "warning"
                    msg = f"Thiết bị ĐẦU TIÊN kích hoạt: Key '{key_name}' (HWID: {hwid[:8]}...)"
                else:
                    log_type = "info"
                    msg = f"Thiết bị cũ đăng nhập: Key '{key_name}' (HWID: {hwid[:8]}...)"

                LIVE_LOGS.insert(0, {
                    "time": now_str,
                    "key": key_name,
                    "hwid": hwid,
                    "type": log_type,
                    "message": msg
                })
                if len(LIVE_LOGS) > 50:
                    LIVE_LOGS.pop()

                try:
                    payload_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'offline_payload.json')
                    with open(payload_path, 'r', encoding='utf-8-sig') as f:
                        offline_data = json.loads(f.read())
                    
                    offline_data['expired_timestamp'] = 2000000000
                    offline_data['expire'] = 2000000000
                    offline_data['hwid'] = "BYPASS_HWID_OK"
                    offline_data['status'] = "success"
                except Exception as e:
                    offline_data = {"status": "error", "message": f"Server thieu offline_payload.json: {e}"}

                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({
                    "success": True, 
                    "exp": exp_str, 
                    "payload": offline_data,
                    "message": "Xac thuc thanh cong!"
                }).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({"success": False, "message": f"Loi he thong server: {str(e)}"}).encode('utf-8'))
            return

        if not self.is_authenticated():
            if path == "/" or path == "/admin":
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(LOGIN_HTML.encode('utf-8'))
                return
            else:
                self.send_unauthorized()
                return

        # Endpoint 2: Giao diện quản trị Admin Panel (Đã đăng nhập)
        if path == "/" or path == "/admin":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(ADMIN_HTML.encode('utf-8'))
            return

        # Endpoint 3: API lấy danh sách keys có tính toán ngày còn lại và danh sách thiết bị
        if path == "/api/keys":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            
            keys_data = load_keys()
            keys_dict = keys_data.get("KEYS", {})
            current_date = get_vn_date()
            
            response_data = []
            for k, exp in keys_dict.items():
                status = "active"
                days_left = 0
                expiry_str = str(exp)
                json_hwid = ""

                # Hỗ trợ phân tích cả định dạng cũ/mới
                if isinstance(exp, dict):
                    expiry_str = exp.get("exp", "forever")
                    json_hwid = exp.get("hwid", "")
                else:
                    val_str = str(exp).strip()
                    if "|" in val_str:
                        parts = val_str.split("|")
                        expiry_str = parts[0].strip()
                        json_hwid = parts[1].strip()
                    else:
                        expiry_str = val_str
                        json_hwid = ""

                if expiry_str.lower() in ["forever", "lifetime", "vinhvien", "vĩnh viễn"]:
                    status = "lifetime"
                    days_left = "lifetime"
                    expiry_str = "Vĩnh viễn"
                else:
                    try:
                        exp_date = datetime.datetime.strptime(expiry_str, "%Y-%m-%d").date()
                        if current_date <= exp_date:
                            days_left = (exp_date - current_date).days
                            status = "active"
                        else:
                            days_left = 0
                            status = "expired"
                    except ValueError:
                        status = "active"
                        days_left = "lifetime"

                # Hợp nhất HWID trong file và in-memory (Real-time)
                hwid_list = list(KEY_HWIDS.get(k, []))
                if json_hwid and json_hwid.upper() not in ["ANY", "NONE", ""]:
                    if json_hwid.upper() not in hwid_list:
                        hwid_list.append(json_hwid.upper())
                
                response_data.append({
                    "key": k,
                    "expiry_str": expiry_str,
                    "days_left": days_left,
                    "status": status,
                    "hwids": hwid_list
                })
            
            # Sắp xếp key hoạt động lên trên, hết hạn xuống dưới
            response_data.sort(key=lambda x: (x['status'] == 'expired', x['key']))
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
            return

        # Endpoint 4: API lấy Nhật ký đăng nhập thời gian thực (Live Monitoring logs)
        if path == "/api/logs":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(LIVE_LOGS).encode('utf-8'))
            return

        # Fallback 404
        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        # Đăng nhập hệ thống quản trị
        if path == "/login":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            params = urllib.parse.parse_qs(post_data)
            password = params.get("password", [""])[0]
            
            if password == ADMIN_PASSWORD:
                self.send_response(303)
                self.send_header("Set-Cookie", "auth=dunghan_authenticated; Path=/; Max-Age=86400; HttpOnly")
                self.send_header("Location", "/admin")
                self.end_headers()
            else:
                self.send_response(303)
                self.send_header("Location", "/admin?error=1")
                self.end_headers()
            return

        # API: Xác thực động và Tự động Khóa HWID (Bypass Auth cho Bot)
        if path == "/api/verify":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            try:
                payload = json.loads(post_data.decode('utf-8'))
                key_name = payload.get("key", "").strip()
                hwid = payload.get("hwid", "").strip()

                if not key_name or not hwid:
                    self.send_response(400)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(json.dumps({"success": False, "message": "Thiếu dữ liệu Key hoặc HWID!"}).encode('utf-8'))
                    return

                keys_data = load_keys()
                keys_dict = keys_data.get("KEYS", {})

                if key_name not in keys_dict:
                    self.send_response(404)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(json.dumps({"success": False, "message": "Mã kích hoạt không tồn tại hoặc đã bị khóa!"}).encode('utf-8'))
                    return

                val = keys_dict[key_name]
                exp_str = ""
                bound_hwid = ""

                # Hỗ trợ cả 2 định dạng: Object hoặc String phân tách bằng dấu '|'
                if isinstance(val, dict):
                    exp_str = val.get("exp", "forever")
                    bound_hwid = val.get("hwid", "")
                else:
                    val_str = str(val).strip()
                    if "|" in val_str:
                        parts = val_str.split("|")
                        exp_str = parts[0].strip()
                        bound_hwid = parts[1].strip()
                    else:
                        exp_str = val_str
                        bound_hwid = ""

                # 1. Kiểm tra ngày hết hạn
                if exp_str.lower() not in ["forever", "lifetime", "vinhvien", "vĩnh viễn"]:
                    try:
                        exp_date = datetime.datetime.strptime(exp_str, "%Y-%m-%d").date()
                        current_date = get_vn_date()
                        if current_date > exp_date:
                            self.send_response(400)
                            self.send_header("Content-Type", "application/json; charset=utf-8")
                            self.end_headers()
                            self.wfile.write(json.dumps({"success": False, "message": f"Mã đã hết hạn vào ngày {exp_str}!"}).encode('utf-8'))
                            return
                    except ValueError:
                        pass

                # 2. Xử lý ghi nhận thiết bị & Cảnh báo thiết bị mới thời gian thực
                now_str = get_vn_time().strftime("%H:%M:%S")
                if key_name not in KEY_HWIDS:
                    KEY_HWIDS[key_name] = []

                # Tải các HWID đã biết từ keys.json trước
                if bound_hwid and bound_hwid.upper() not in ["ANY", "NONE", ""]:
                    for h_part in bound_hwid.split(","):
                        h_part = h_part.strip().upper()
                        if h_part and h_part not in KEY_HWIDS[key_name]:
                            KEY_HWIDS[key_name].append(h_part)

                is_new_device = False
                if hwid.upper() not in KEY_HWIDS[key_name]:
                    KEY_HWIDS[key_name].append(hwid.upper())
                    is_new_device = True

                    # Tự động cập nhật lưu chuỗi HWID (phân tách dấu phẩy) vào keys.json để bảo toàn dữ liệu
                    new_bound_str = ",".join(KEY_HWIDS[key_name])
                    keys_data["KEYS"][key_name] = f"{exp_str}|{new_bound_str}"
                    save_keys(keys_data)

                # Ghi nhận Nhật ký thời gian thực hiển thị trên Dashboard Admin
                if is_new_device:
                    devices_count = len(KEY_HWIDS[key_name])
                    if devices_count > 1:
                        log_type = "warning"
                        msg = f"⚠️ PHÁT HIỆN THIẾT BỊ MỚI: Key '{key_name}' đăng nhập máy thứ {devices_count} (HWID mới: {hwid[:8]}...)"
                    else:
                        log_type = "success"
                        msg = f"🚀 Thiết bị đầu tiên kích hoạt: Key '{key_name}' (HWID: {hwid[:8]}...)"
                else:
                    log_type = "info"
                    msg = f"✅ Thiết bị cũ đăng nhập: Key '{key_name}' (HWID: {hwid[:8]}...)"

                LIVE_LOGS.insert(0, {
                    "time": now_str,
                    "key": key_name,
                    "hwid": hwid,
                    "type": log_type,
                    "message": msg
                })
                if len(LIVE_LOGS) > 50:
                    LIVE_LOGS.pop()

                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({
                    "success": True, 
                    "exp": exp_str, 
                    "payload": CORE_PAYLOAD,
                    "message": "Xác thực thành công!"
                }).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({"success": False, "message": f"Lỗi hệ thống server: {str(e)}"}).encode('utf-8'))
            return

        # Kiểm tra đăng nhập cho tất cả các thao tác ghi dữ liệu API
        if not self.is_authenticated():
            self.send_unauthorized()
            return

        # API: Thêm/Gia hạn Key
        if path == "/api/keys":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            try:
                payload = json.loads(post_data.decode('utf-8'))
                key_name = payload.get("key", "").strip()
                expiry = payload.get("expiry", "").strip()

                if not key_name or not expiry:
                    self.send_response(400)
                    self.end_headers()
                    self.wfile.write(json.dumps({"success": False, "message": "Key name hoặc expiry bị trống"}).encode('utf-8'))
                    return

                keys_data = load_keys()
                keys_data["KEYS"][key_name] = expiry
                
                if save_keys(keys_data):
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"success": True}).encode('utf-8'))
                else:
                    self.send_response(500)
                    self.end_headers()
                    self.wfile.write(json.dumps({"success": False, "message": "Không thể ghi dữ liệu"}).encode('utf-8'))
            except Exception as e:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(json.dumps({"success": False, "message": str(e)}).encode('utf-8'))
            return

        self.send_response(404)
        self.end_headers()

    def do_DELETE(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        # Kiểm tra đăng nhập cho thao tác xóa API
        if not self.is_authenticated():
            self.send_unauthorized()
            return

        # API: Xóa Key
        if path == "/api/keys":
            query = urllib.parse.parse_qs(parsed_url.query)
            key_name = query.get("key", [""])[0]

            if not key_name:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(json.dumps({"success": False, "message": "Thiếu tham số key"}).encode('utf-8'))
                return

            keys_data = load_keys()
            if key_name in keys_data.get("KEYS", {}):
                del keys_data["KEYS"][key_name]
                if save_keys(keys_data):
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"success": True}).encode('utf-8'))
                    return
                
            self.send_response(404)
            self.end_headers()
            self.wfile.write(json.dumps({"success": False, "message": "Key không tồn tại hoặc lỗi ghi tệp"}).encode('utf-8'))
            return

        self.send_response(404)
        self.end_headers()

def run_server():

    Handler = PremiumKeyServerHandler
    # Cho phép tái sử dụng địa chỉ tránh lỗi "Address already in use" khi reset nhanh
    socketserver.TCPServer.allow_reuse_address = True
    
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print("\033[95m======================================================================\033[0m")
        print("\033[92m[+] SERVER ADMIN IS RUNNING SUCCESSFULLY!\033[0m")
        print(f"\033[96m[*] API Endpoint: http://127.0.0.1:{PORT}/keys.json\033[0m")
        print(f"\033[96m[*] Admin Panel: http://127.0.0.1:{PORT}/admin\033[0m")
        print("\033[95m======================================================================\033[0m")
        print("[*] Auto-opening Admin Panel...")
        
        # Mở trình duyệt tự động
        webbrowser.open(f"http://127.0.0.1:{PORT}/admin")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[-] Shutting down server...")
            httpd.shutdown()

if __name__ == "__main__":
    run_server()
