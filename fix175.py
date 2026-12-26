import pathlib
p=pathlib.Path(r'C:\Users\new-chia\.hermes\mattermost_listener.py')
t=p.read_text(encoding='utf-8',errors='ignore')
t=t.replace('["cmd., ./c., cmd_text]','["cmd","/c",cmd_text]')
t=t.replace('["bash","-c",cmd_text]','["cmd","/c",cmd_text]')
p.write_text(t,encoding='utf-8')
print('FIXED')
