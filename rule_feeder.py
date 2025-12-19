from dotenv import load_dotenv
import os

load_dotenv()

provider_path = os.getenv("RULE_PROVIDER")
buffered = ''
def feed():
    '''
    consume all lines under provider path and return lines obtained
    this function is not thread safe
    '''
    global buffered
    print('feeder waiting for data...', flush=True)
    with open(provider_path, 'r', encoding='utf-8') as fr:
        data = fr.read()
        if len(data) == 0:
            raise BrokenPipeError('this pipe no longer provides data.')
    # carry over buffer
    lines = [line for line in (buffered+data).split('\n') if line != '']
    if data[-1] != '\n':
        # last line is buffered and carried over
        buffered = lines[-1]
        return lines[:-1]
    return lines

if __name__ == '__main__':
    for line in feed():
        print(line)
    print(feed())