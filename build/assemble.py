R = lambda n: open('build/' + n, encoding='utf-8').read().strip()
p = R('page.html').replace('@@ICON@@', R('icon.txt')).replace('@@RANGS@@', R('rangs.json')).replace('@@TFT@@', R('tft.json').replace('</', '<\\/')).replace('@@DATA@@', R('data.json').replace('</', '<\\/'))
open('nuzlocke-lol.html', 'w', encoding='utf-8', newline='\n').write(p + '\n')
