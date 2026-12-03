import math, hashlib
#!/usr/bin/env python3
"""
Gerador Automatico de Paginas SEO Estaticas + Sitemap XML — GUILD IMOB
Cria 1 pagina leve (~2 KB) por imovel em /imovel/<slug>/index.html com:
- Titulo SEO (50-60 chars) e Meta Description (145-160 chars) otimizados p/ Google
- Favicon oficial do Brasao GUILD IMOB (/favicon.png)
- Open Graph (og:title, og:description, og:image) p/ preview rico no WhatsApp
- JSON-LD RealEstateListing (preco, moeda BRL, endereco)
- Redirecionamento instantaneo para /?imovel=<slug> para visitantes humanos
"""
import html, json, os, re, shutil, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

API_URL = "https://script.google.com/macros/s/AKfycbx8WPOIIrLHjj_e9s_ZgXpriYzY4pTQi1N0a-LTbSSlacUMxE9l0dHioUTAga7-_LTp4A/exec"
SITE_URL = "https://guildimob.com"
DEFAULT_LAUNCH_LOTS = {"harmonis":[{"q":"A","l":"02","t":"FUNDO AREA VERDE","m":658.66,"v":625727,"va":531867.95},{"q":"A","l":"03","t":"FUNDO AREA VERDE","m":1027.66,"v":976277,"va":829835.45},{"q":"A","l":"04","t":"FUNDO AREA VERDE","m":1027.66,"v":976277,"va":829835.45},{"q":"A","l":"05","t":"FUNDO AREA VERDE","m":685.11,"v":650854.5,"va":553226.33},{"q":"A","l":"06","t":"FUNDO AREA VERDE","m":685.11,"v":650854.5,"va":553226.33},{"q":"A","l":"08","t":"FUNDO AREA VERDE","m":685.11,"v":650854.5,"va":553226.33},{"q":"A","l":"09","t":"FUNDO AREA VERDE","m":590.15,"v":560642.5,"va":476546.13},{"q":"A","l":"10","t":"FUNDO AREA VERDE","m":590.16,"v":560652,"va":476554.2},{"q":"A","l":"11","t":"FUNDO AREA VERDE","m":590.16,"v":560652,"va":476554.2},{"q":"A","l":"12","t":"FUNDO AREA VERDE","m":572.39,"v":543770.5,"va":462204.93},{"q":"A","l":"13","t":"FUNDO AREA VERDE","m":566.81,"v":538469.5,"va":457699.08},{"q":"A","l":"14","t":"FUNDO AREA VERDE","m":606.17,"v":575861.5,"va":489482.28},{"q":"B","l":"01","t":"FUNDO AREA VERDE","m":454.7,"v":431965,"va":367170.25},{"q":"B","l":"02","t":"FUNDO AREA VERDE","m":452.2,"v":429590,"va":365151.5},{"q":"B","l":"03","t":"FUNDO AREA VERDE","m":454.08,"v":431376,"va":366669.6},{"q":"B","l":"06","t":"GOLFE","m":434.17,"v":499295.5,"va":424401.18},{"q":"C","l":"03","t":"ILHA","m":465.24,"v":441978,"va":375681.3},{"q":"C","l":"04","t":"ILHA","m":465.15,"v":441892.5,"va":375608.63},{"q":"C","l":"05","t":"ESQUINA","m":564,"v":558360,"va":474606},{"q":"C","l":"06","t":"ESQUINA","m":509.33,"v":504236.7,"va":428601.2},{"q":"C","l":"07","t":"ILHA","m":511.05,"v":485497.5,"va":412672.88},{"q":"C","l":"08","t":"ILHA","m":511.05,"v":485497.5,"va":412672.88},{"q":"C","l":"09","t":"ILHA","m":511.05,"v":485497.5,"va":412672.88},{"q":"D","l":"01","t":"ILHA","m":453.91,"v":431214.5,"va":366532.33},{"q":"D","l":"02","t":"ILHA","m":452.85,"v":430207.5,"va":365676.38},{"q":"D","l":"03","t":"ILHA","m":462.98,"v":439831,"va":373856.35},{"q":"D","l":"04","t":"ILHA","m":462.98,"v":439831,"va":373856.35},{"q":"D","l":"05","t":"ILHA","m":462.98,"v":439831,"va":373856.35},{"q":"D","l":"06","t":"ILHA","m":462.99,"v":439840.5,"va":373864.43},{"q":"D","l":"07","t":"ILHA","m":462.99,"v":439840.5,"va":373864.43},{"q":"D","l":"08","t":"ILHA","m":462.99,"v":439840.5,"va":373864.43},{"q":"D","l":"09","t":"ILHA","m":462.99,"v":439840.5,"va":373864.43},{"q":"D","l":"10","t":"ILHA","m":479.25,"v":455287.5,"va":386994.38},{"q":"D","l":"11","t":"ESQUINA","m":563.46,"v":535287,"va":454993.95},{"q":"D","l":"12","t":"ESQUINA","m":580.47,"v":574665.3,"va":488465.51},{"q":"D","l":"13","t":"ILHA","m":533.12,"v":506464,"va":430494.4},{"q":"D","l":"14","t":"ILHA","m":550.75,"v":523212.5,"va":444730.63},{"q":"D","l":"16","t":"ILHA","m":499.97,"v":474971.5,"va":403725.78},{"q":"D","l":"17","t":"ILHA","m":485.99,"v":461690.5,"va":392436.93},{"q":"D","l":"18","t":"ILHA","m":613.48,"v":582806,"va":495385.1},{"q":"D","l":"19","t":"ILHA","m":639.14,"v":607183,"va":516105.55},{"q":"D","l":"20","t":"ESQUINA","m":751.66,"v":744143.4,"va":632521.89},{"q":"D","l":"21","t":"ESQUINA PREMIUM","m":644.1,"v":679525.5,"va":577596.68},{"q":"D","l":"22","t":"PARQUE","m":450,"v":472500,"va":401625},{"q":"D","l":"23","t":"PARQUE","m":450,"v":472500,"va":401625},{"q":"D","l":"24","t":"PARQUE","m":450,"v":472500,"va":401625},{"q":"D","l":"26","t":"PARQUE","m":450,"v":472500,"va":401625},{"q":"D","l":"27","t":"PARQUE","m":450,"v":472500,"va":401625},{"q":"D","l":"28","t":"ESQUINA","m":615.57,"v":609414.3,"va":518002.16},{"q":"E","l":"04","t":"ILHA","m":510.26,"v":484747,"va":412034.95},{"q":"E","l":"05","t":"ILHA","m":451.73,"v":429143.5,"va":364771.98},{"q":"E","l":"06","t":"ILHA","m":451.73,"v":429143.5,"va":364771.98},{"q":"E","l":"07","t":"ESQUINA","m":594.51,"v":588564.9,"va":500280.17},{"q":"E","l":"08","t":"ESQUINA PREMIUM","m":572.4,"v":603882,"va":513299.7},{"q":"E","l":"09","t":"PARQUE","m":510,"v":535500,"va":455175},{"q":"E","l":"10","t":"PARQUE","m":510,"v":535500,"va":455175},{"q":"E","l":"11","t":"PARQUE","m":586.95,"v":616297.5,"va":523852.88},{"q":"F","l":"02","t":"ILHA","m":578.91,"v":549964.5,"va":467469.83},{"q":"F","l":"06","t":"SOL DA MANHÃ","m":457.61,"v":450745.85,"va":383133.97},{"q":"F","l":"08","t":"SOL DA MANHÃ","m":450,"v":443250,"va":376762.5},{"q":"F","l":"09","t":"SOL DA MANHÃ","m":475.2,"v":468072,"va":397861.2},{"q":"F","l":"11","t":"SOL DA MANHÃ","m":468.04,"v":461019.4,"va":391866.49},{"q":"F","l":"13","t":"SOL DA MANHÃ","m":479.11,"v":471923.35,"va":401134.85},{"q":"F","l":"14","t":"ESQUINA PREMIUM","m":580.29,"v":612205.95,"va":520375.06},{"q":"F","l":"15","t":"ESQUINA","m":718.72,"v":711532.8,"va":604802.88},{"q":"F","l":"16","t":"ILHA","m":479.17,"v":455211.5,"va":386929.78},{"q":"F","l":"17","t":"ILHA","m":473.64,"v":449958,"va":382464.3},{"q":"F","l":"18","t":"ILHA","m":468.1,"v":444695,"va":377990.75},{"q":"F","l":"19","t":"ILHA","m":462.56,"v":439432,"va":373517.2},{"q":"F","l":"20","t":"ILHA","m":555.19,"v":527430.5,"va":448315.93},{"q":"F","l":"21","t":"ILHA","m":899.3,"v":854335,"va":726184.75},{"q":"F","l":"22","t":"ILHA","m":809.63,"v":769148.5,"va":653776.23},{"q":"F","l":"23","t":"FUNDO AREA VERDE","m":469.03,"v":445578.5,"va":378741.73},{"q":"F","l":"24","t":"FUNDO AREA VERDE","m":488.05,"v":463647.5,"va":394100.38},{"q":"F","l":"28","t":"FUNDO AREA VERDE","m":450,"v":427500,"va":363375},{"q":"F","l":"29","t":"FUNDO AREA VERDE","m":450,"v":427500,"va":363375},{"q":"G","l":"01","t":"FUNDO AREA VERDE","m":450.99,"v":428440.5,"va":364174.43},{"q":"G","l":"05","t":"FUNDO AREA VERDE","m":457.11,"v":434254.5,"va":369116.33},{"q":"G","l":"06","t":"FUNDO AREA VERDE","m":695.61,"v":660829.5,"va":561705.08},{"q":"G","l":"07","t":"FUNDO AREA VERDE","m":1202.19,"v":1142080.5,"va":970768.43},{"q":"G","l":"08","t":"FUNDO AREA VERDE","m":809,"v":768550,"va":653267.5},{"q":"G","l":"09","t":"ILHA","m":1090.07,"v":1035566.5,"va":880231.53},{"q":"G","l":"11","t":"ILHA","m":516.33,"v":490513.5,"va":416936.48},{"q":"G","l":"12","t":"ILHA","m":510.8,"v":485260,"va":412471},{"q":"G","l":"13","t":"ILHA","m":505.26,"v":479997,"va":407997.45},{"q":"G","l":"14","t":"ESQUINA","m":612.68,"v":606553.2,"va":515570.22},{"q":"G","l":"15","t":"ESQUINA PREMIUM","m":573.18,"v":604704.9,"va":513999.17},{"q":"G","l":"16","t":"SOL DA MANHÃ","m":505.2,"v":497622,"va":422978.7},{"q":"G","l":"17","t":"SOL DA MANHÃ","m":510.73,"v":503069.05,"va":427608.69},{"q":"G","l":"18","t":"SOL DA MANHÃ","m":516.27,"v":508525.95,"va":432247.06},{"q":"G","l":"19","t":"SOL DA MANHÃ","m":521.81,"v":513982.85,"va":436885.42},{"q":"G","l":"20","t":"SOL DA MANHÃ","m":519.64,"v":511845.4,"va":435068.59},{"q":"G","l":"21","t":"SOL DA MANHÃ","m":525.01,"v":517134.85,"va":439564.62},{"q":"G","l":"22","t":"SOL DA MANHÃ","m":530.39,"v":522434.15,"va":444069.03},{"q":"G","l":"23","t":"SOL DA MANHÃ","m":527.77,"v":519853.45,"va":441875.43},{"q":"G","l":"27","t":"FUNDO AREA VERDE","m":450,"v":427500,"va":363375},{"q":"H","l":"06","t":"FUNDO AREA VERDE","m":450,"v":427500,"va":363375},{"q":"H","l":"07","t":"FUNDO AREA VERDE","m":475.19,"v":451430.5,"va":383715.93},{"q":"H","l":"08","t":"FUNDO AREA VERDE","m":934.3,"v":887585,"va":754447.25},{"q":"H","l":"09","t":"FUNDO AREA VERDE","m":525.23,"v":498968.5,"va":424123.23},{"q":"H","l":"10","t":"FUNDO AREA VERDE","m":474.09,"v":450385.5,"va":382827.68},{"q":"H","l":"11","t":"FUNDO AREA VERDE","m":474.26,"v":450547,"va":382964.95},{"q":"H","l":"12","t":"FUNDO AREA VERDE","m":474.43,"v":450708.5,"va":383102.23},{"q":"I","l":"01","t":"ESQUINA","m":587.46,"v":581585.4,"va":494347.59},{"q":"I","l":"02","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"I","l":"03","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"I","l":"04","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"I","l":"05","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"I","l":"06","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"I","l":"07","t":"ILHA","m":739.64,"v":702658,"va":597259.3},{"q":"I","l":"09","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"I","l":"10","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"I","l":"11","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"I","l":"12","t":"ESQUINA","m":492.62,"v":487693.8,"va":414539.73},{"q":"I","l":"14","t":"ILHA","m":544.73,"v":517493.5,"va":439869.48},{"q":"I","l":"15","t":"ILHA","m":614.84,"v":584098,"va":496483.3},{"q":"I","l":"16","t":"ILHA","m":579.3,"v":550335,"va":467784.75},{"q":"I","l":"17","t":"ILHA","m":550.06,"v":522557,"va":444173.45},{"q":"I","l":"18","t":"ILHA","m":555.01,"v":527259.5,"va":448170.58},{"q":"I","l":"19","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"I","l":"20","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"I","l":"21","t":"ESQUINA","m":672.77,"v":666042.3,"va":566135.96},{"q":"J","l":"01","t":"ESQUINA","m":550.98,"v":545470.2,"va":463649.67},{"q":"J","l":"02","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"J","l":"03","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"J","l":"04","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"J","l":"05","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"J","l":"06","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"J","l":"07","t":"ILHA","m":735,"v":698250,"va":593512.5},{"q":"J","l":"08","t":"ILHA","m":786.97,"v":747621.5,"va":635478.28},{"q":"J","l":"09","t":"ILHA","m":733.61,"v":696929.5,"va":592390.08},{"q":"J","l":"10","t":"ILHA","m":1000.69,"v":950655.5,"va":808057.18},{"q":"J","l":"11","t":"ILHA","m":824.74,"v":783503,"va":665977.55},{"q":"J","l":"13","t":"ESQUINA","m":595.07,"v":589119.3,"va":500751.41},{"q":"J","l":"14","t":"ILHA","m":464.9,"v":441655,"va":375406.75},{"q":"J","l":"15","t":"ILHA","m":478.39,"v":454470.5,"va":386299.93},{"q":"J","l":"16","t":"ILHA","m":465,"v":441750,"va":375487.5},{"q":"J","l":"17","t":"ILHA","m":465,"v":441750,"va":375487.5},{"q":"J","l":"18","t":"ILHA","m":465,"v":441750,"va":375487.5},{"q":"J","l":"19","t":"ILHA","m":465,"v":441750,"va":375487.5},{"q":"J","l":"20","t":"ILHA","m":465,"v":441750,"va":375487.5},{"q":"J","l":"21","t":"ILHA","m":465,"v":441750,"va":375487.5},{"q":"J","l":"22","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"J","l":"23","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"J","l":"24","t":"ESQUINA PREMIUM","m":524.7,"v":553558.5,"va":470524.73},{"q":"J","l":"25","t":"ESQUINA PREMIUM","m":632.04,"v":666802.2,"va":566781.87},{"q":"J","l":"26","t":"SOL DA MANHÃ","m":450,"v":443250,"va":376762.5},{"q":"J","l":"27","t":"SOL DA MANHÃ","m":450,"v":443250,"va":376762.5},{"q":"J","l":"28","t":"ILHA","m":678.84,"v":644898,"va":548163.3},{"q":"J","l":"29","t":"ILHA","m":1227.72,"v":1166334,"va":991383.9},{"q":"J","l":"30","t":"ILHA","m":698.61,"v":663679.5,"va":564127.58},{"q":"J","l":"31","t":"ILHA","m":603.51,"v":573334.5,"va":487334.33},{"q":"J","l":"32","t":"ILHA","m":551.17,"v":523611.5,"va":445069.78},{"q":"J","l":"33","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"J","l":"35","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"J","l":"36","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"J","l":"37","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"J","l":"38","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"J","l":"39","t":"ILHA","m":525,"v":498750,"va":423937.5},{"q":"J","l":"40","t":"ESQUINA","m":636.29,"v":629927.1,"va":535438.04},{"q":"K","l":"01","t":"ESQUINA PREMIUM","m":586.09,"v":618324.95,"va":525576.21},{"q":"K","l":"02","t":"PARQUE","m":450,"v":472500,"va":401625},{"q":"K","l":"03","t":"PARQUE","m":450,"v":472500,"va":401625},{"q":"K","l":"04","t":"PARQUE","m":450,"v":472500,"va":401625},{"q":"K","l":"08","t":"ESQUINA PREMIUM","m":585.22,"v":617407.1,"va":524796.04},{"q":"K","l":"09","t":"SOL DA MANHÃ","m":739.02,"v":727934.7,"va":618744.5},{"q":"K","l":"10","t":"SOL DA MANHÃ","m":677.24,"v":667081.4,"va":567019.19},{"q":"K","l":"11","t":"SOL DA MANHÃ","m":452.47,"v":445682.95,"va":378830.51},{"q":"K","l":"15","t":"SOL DA MANHÃ","m":450,"v":443250,"va":376762.5},{"q":"K","l":"16","t":"SOL DA MANHÃ","m":450,"v":443250,"va":376762.5},{"q":"K","l":"18","t":"SOL DA MANHÃ","m":450,"v":443250,"va":376762.5},{"q":"K","l":"19","t":"SOL DA MANHÃ","m":450,"v":443250,"va":376762.5},{"q":"K","l":"20","t":"ESQUINA PREMIUM","m":651.95,"v":687807.25,"va":584636.16},{"q":"K","l":"21","t":"ESQUINA","m":613.39,"v":607256.1,"va":516167.69},{"q":"K","l":"22","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"K","l":"23","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"K","l":"24","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"K","l":"25","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"K","l":"26","t":"ILHA","m":458.39,"v":435470.5,"va":370149.93},{"q":"K","l":"27","t":"ILHA","m":485.36,"v":461092,"va":391928.2},{"q":"K","l":"28","t":"ILHA","m":461.97,"v":438871.5,"va":373040.78},{"q":"K","l":"29","t":"ILHA","m":813.11,"v":772454.5,"va":656586.33},{"q":"K","l":"30","t":"ILHA","m":963.55,"v":915372.5,"va":778066.63},{"q":"K","l":"31","t":"ILHA","m":762.13,"v":724023.5,"va":615419.98},{"q":"K","l":"32","t":"ILHA","m":678.89,"v":644945.5,"va":548203.68},{"q":"K","l":"33","t":"ILHA","m":489.51,"v":465034.5,"va":395279.33},{"q":"K","l":"34","t":"SOL DA MANHÃ","m":451.78,"v":445003.3,"va":378252.81},{"q":"K","l":"36","t":"SOL DA MANHÃ","m":450,"v":443250,"va":376762.5},{"q":"K","l":"37","t":"SOL DA MANHÃ","m":450,"v":443250,"va":376762.5},{"q":"K","l":"38","t":"SOL DA MANHÃ","m":450,"v":443250,"va":376762.5},{"q":"K","l":"39","t":"SOL DA MANHÃ","m":450,"v":443250,"va":376762.5},{"q":"K","l":"41","t":"ESQUINA PREMIUM","m":509.33,"v":537343.15,"va":456741.68},{"q":"K","l":"42","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"K","l":"43","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"K","l":"44","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"K","l":"45","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"K","l":"46","t":"ILHA","m":464.54,"v":441313,"va":375116.05},{"q":"K","l":"47","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"K","l":"48","t":"ILHA","m":450,"v":427500,"va":363375},{"q":"K","l":"50","t":"ILHA","m":497.27,"v":472406.5,"va":401545.53},{"q":"L","l":"02","t":"SOL DA MANHÃ","m":450.35,"v":443594.75,"va":377055.54},{"q":"L","l":"04","t":"SOL DA MANHÃ","m":451.5,"v":444727.5,"va":378018.38},{"q":"L","l":"07","t":"ESQUINA PREMIUM","m":754.71,"v":796219.05,"va":676786.19},{"q":"L","l":"09","t":"ILHA","m":451.5,"v":428925,"va":364586.25},{"q":"L","l":"10","t":"ILHA","m":451.5,"v":428925,"va":364586.25},{"q":"L","l":"12","t":"ILHA","m":451.5,"v":428925,"va":364586.25},{"q":"L","l":"13","t":"ILHA","m":451.5,"v":428925,"va":364586.25},{"q":"L","l":"14","t":"ILHA","m":451.5,"v":428925,"va":364586.25},{"q":"L","l":"15","t":"ILHA","m":451.5,"v":428925,"va":364586.25},{"q":"L","l":"16","t":"ESQUINA PREMIUM","m":603.33,"v":636513.15,"va":541036.18},{"q":"M","l":"01","t":"ILHA","m":635.28,"v":603516,"va":512988.6},{"q":"M","l":"02","t":"ILHA","m":580.81,"v":551769.5,"va":469004.08},{"q":"M","l":"03","t":"ILHA","m":560.01,"v":532009.5,"va":452208.08},{"q":"M","l":"04","t":"ILHA","m":539.22,"v":512259,"va":435420.15},{"q":"M","l":"06","t":"ILHA","m":497.62,"v":472739,"va":401828.15},{"q":"M","l":"07","t":"ILHA","m":476.82,"v":452979,"va":385032.15},{"q":"M","l":"09","t":"ESQUINA","m":505.71,"v":500652.9,"va":425554.97},{"q":"M","l":"10","t":"ESQUINA","m":701.53,"v":694514.7,"va":590337.5},{"q":"M","l":"11","t":"ILHA","m":597.9,"v":568005,"va":482804.25},{"q":"M","l":"12","t":"ILHA","m":505.95,"v":480652.5,"va":408554.63},{"q":"M","l":"13","t":"ILHA","m":526.75,"v":500412.5,"va":425350.63},{"q":"M","l":"14","t":"ILHA","m":547.55,"v":520172.5,"va":442146.63},{"q":"M","l":"15","t":"ILHA","m":568.34,"v":539923,"va":458934.55},{"q":"M","l":"16","t":"ILHA","m":553.5,"v":525825,"va":446951.25},{"q":"M","l":"17","t":"PARQUE","m":532.32,"v":558936,"va":475095.6},{"q":"M","l":"18","t":"ESQUINA PREMIUM","m":638.91,"v":674050.05,"va":572942.54},{"q":"M","l":"19","t":"SOL DA MANHÃ","m":497.68,"v":490214.8,"va":416682.58},{"q":"M","l":"20","t":"SOL DA MANHÃ","m":471.34,"v":464269.9,"va":394629.42},{"q":"M","l":"21","t":"ESQUINA PREMIUM","m":586.59,"v":618852.45,"va":526024.58},{"q":"N","l":"01","t":"ESQUINA","m":704.29,"v":697247.1,"va":592660.04},{"q":"N","l":"02","t":"ILHA","m":455,"v":432250,"va":367412.5},{"q":"N","l":"03","t":"ILHA","m":455,"v":432250,"va":367412.5},{"q":"N","l":"04","t":"ILHA","m":455,"v":432250,"va":367412.5},{"q":"N","l":"05","t":"ILHA","m":455,"v":432250,"va":367412.5},{"q":"N","l":"06","t":"ESQUINA","m":690.14,"v":683238.6,"va":580752.81},{"q":"N","l":"07","t":"ESQUINA","m":532.86,"v":527531.4,"va":448401.69},{"q":"N","l":"08","t":"ILHA","m":455,"v":432250,"va":367412.5},{"q":"N","l":"09","t":"ILHA","m":455,"v":432250,"va":367412.5},{"q":"N","l":"10","t":"ILHA","m":455,"v":432250,"va":367412.5},{"q":"N","l":"12","t":"ILHA","m":455,"v":432250,"va":367412.5},{"q":"N","l":"13","t":"ILHA","m":455,"v":432250,"va":367412.5},{"q":"N","l":"14","t":"ESQUINA","m":526.22,"v":520957.8,"va":442814.13},{"q":"O","l":"01","t":"FUNDO AREA VERDE","m":488.8,"v":464360,"va":394706},{"q":"O","l":"02","t":"FUNDO AREA VERDE","m":496.76,"v":471922,"va":401133.7},{"q":"O","l":"03","t":"FUNDO AREA VERDE","m":506.01,"v":480709.5,"va":408603.08},{"q":"O","l":"04","t":"FUNDO AREA VERDE","m":583.58,"v":554401,"va":471240.85},{"q":"O","l":"05","t":"LAGO","m":718.28,"v":826022,"va":702118.7},{"q":"O","l":"07","t":"LAGO","m":453.93,"v":522019.5,"va":443716.58},{"q":"O","l":"10","t":"PARQUE","m":490.62,"v":515151,"va":437878.35},{"q":"O","l":"12","t":"PARQUE","m":532.35,"v":558967.5,"va":475122.38},{"q":"O","l":"13","t":"PARQUE","m":480.46,"v":504483,"va":428810.55},{"q":"O","l":"14","t":"PARQUE","m":450.58,"v":473109,"va":402142.65},{"q":"P","l":"02","t":"PARQUE","m":490.4,"v":514920,"va":437682},{"q":"P","l":"03","t":"PARQUE","m":508.3,"v":533715,"va":453657.75},{"q":"P","l":"04","t":"PARQUE","m":540.41,"v":567430.5,"va":482315.93},{"q":"P","l":"05","t":"PARQUE","m":523.84,"v":550032,"va":467527.2},{"q":"P","l":"06","t":"PARQUE","m":484.2,"v":508410,"va":432148.5},{"q":"P","l":"07","t":"PARQUE","m":444.56,"v":466788,"va":396769.8},{"q":"P","l":"08","t":"PARQUE","m":451.89,"v":474484.5,"va":403311.83},{"q":"P","l":"10","t":"PARQUE","m":465.59,"v":488869.5,"va":415539.08},{"q":"P","l":"11","t":"PARQUE","m":474.15,"v":497857.5,"va":423178.88},{"q":"P","l":"12","t":"PARQUE","m":505.98,"v":531279,"va":451587.15},{"q":"P","l":"13","t":"PARQUE","m":510.93,"v":536476.5,"va":456005.03},{"q":"R","l":"01","t":"ESQUINA PREMIUM","m":896.06,"v":945343.3,"va":803541.81},{"q":"R","l":"02","t":"PARQUE","m":507.83,"v":533221.5,"va":453238.28},{"q":"R","l":"03","t":"PARQUE","m":508.72,"v":534156,"va":454032.6},{"q":"R","l":"04","t":"PARQUE","m":509.59,"v":535069.5,"va":454809.08},{"q":"R","l":"05","t":"PARQUE","m":584.13,"v":613336.5,"va":521336.03},{"q":"R","l":"06","t":"PARQUE","m":707.05,"v":742402.5,"va":631042.13},{"q":"R","l":"07","t":"PARQUE","m":609.03,"v":639481.5,"va":543559.28},{"q":"R","l":"08","t":"PARQUE","m":508.8,"v":534240,"va":454104},{"q":"R","l":"09","t":"PARQUE","m":450.22,"v":472731,"va":401821.35},{"q":"R","l":"10","t":"PARQUE","m":450.89,"v":473434.5,"va":402419.33},{"q":"R","l":"11","t":"PARQUE","m":454.62,"v":477351,"va":405748.35},{"q":"R","l":"12","t":"PARQUE","m":468.12,"v":491526,"va":417797.1},{"q":"R","l":"13","t":"PARQUE","m":456.25,"v":479062.5,"va":407203.13},{"q":"S","l":"05","t":"PARQUE","m":450,"v":472500,"va":401625},{"q":"S","l":"06","t":"PARQUE","m":450,"v":472500,"va":401625},{"q":"S","l":"07","t":"PARQUE","m":458,"v":480900,"va":408765},{"q":"S","l":"09","t":"GOLFE","m":476.45,"v":547917.5,"va":465729.88},{"q":"S","l":"10","t":"GOLFE","m":476.53,"v":548009.5,"va":465808.08}],"guestier3":[{"q":"B","l":"04","t":"PADRÃO","m":300.49,"v":252411.6,"va":239791.02},{"q":"B","l":"05","t":"PADRÃO","m":300.49,"v":252411.6,"va":239791.02},{"q":"B","l":"09","t":"PADRÃO","m":300.49,"v":252411.6,"va":239791.02},{"q":"B","l":"10","t":"PADRÃO","m":300.49,"v":252411.6,"va":239791.02},{"q":"B","l":"11","t":"PADRÃO","m":300.49,"v":252411.6,"va":239791.02},{"q":"B","l":"16","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"B","l":"17","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"B","l":"18","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"B","l":"20","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"B","l":"21","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"B","l":"22","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"B","l":"23","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"L","l":"19","t":"PADRÃO","m":315.5,"v":265020,"va":251769},{"q":"L","l":"23","t":"PADRÃO","m":315.5,"v":265020,"va":251769},{"q":"M","l":"09","t":"PADRÃO","m":300,"v":249900,"va":237405},{"q":"M","l":"10","t":"PADRÃO","m":300,"v":249900,"va":237405},{"q":"M","l":"11","t":"PADRÃO","m":300,"v":249900,"va":237405},{"q":"M","l":"13","t":"PADRÃO","m":300.13,"v":250008.29,"va":237507.88},{"q":"M","l":"14","t":"PADRÃO","m":300,"v":249900,"va":237405},{"q":"M","l":"18","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"M","l":"19","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"M","l":"20","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"M","l":"21","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"M","l":"22","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"M","l":"23","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"M","l":"26","t":"PADRÃO","m":304.72,"v":253831.76,"va":241140.17},{"q":"M","l":"27","t":"PADRÃO","m":307.56,"v":256197.48,"va":243387.61},{"q":"N","l":"01","t":"ESQUINA","m":460.55,"v":414495,"va":393770.25},{"q":"N","l":"15","t":"PADRÃO","m":363,"v":326700,"va":310365}]}
DEFAULT_LAUNCH_LOTS['horizon'] = [{"q": "TORRE-U", "l": "601", "m": 74.0, "hidePrice": True, "t": "Apto 601 • 74 m² • 3 Dorms (1 Suíte) • 1 Vaga • Pronto p/ Morar", "tipo": "Apartamento", "finalidade": "VENDA", "andar": 6, "quartos": 3, "suites": 1, "banheiros": 2, "vagas": 1, "pos": "6º Andar • Final 01 (Nascente / Rua Severino Lins) • 1 Vaga", "p": "Pronto para Morar (Entregue Nov/2025) • Entrada 20% + 80% Financiamento Bancário. Atendimento Private sob consulta.", "v": 0, "va": 0, "customTitle": "Apartamento 601 (74 m²) 3 Dorms — Horizon Residencial Vila Aviação", "customDesc": "Apartamento 601 (6º Andar, Final 01, 74 m²) pronto para morar no Horizon Residencial Vila Aviação Bauru. 3 dormitórios (1 suíte), varanda grill e 1 vaga."}, {"q": "TORRE-U", "l": "701", "m": 74.0, "hidePrice": True, "t": "Apto 701 • 74 m² • 3 Dorms (1 Suíte) • 2 Vagas • Pronto p/ Morar", "tipo": "Apartamento", "finalidade": "VENDA", "andar": 7, "quartos": 3, "suites": 1, "banheiros": 2, "vagas": 2, "pos": "7º Andar • Final 01 (Nascente / Rua Severino Lins) • 2 Vagas", "p": "Pronto para Morar (Entregue Nov/2025) • Entrada 20% + 80% Financiamento Bancário. Atendimento Private sob consulta.", "v": 0, "va": 0, "customTitle": "Apartamento 701 (74 m²) 2 Vagas — Horizon Residencial Vila Aviação", "customDesc": "Apartamento 701 (7º Andar, Final 01, 74 m²) com 2 vagas de garagem no Horizon Residencial Vila Aviação. 3 dormitórios (1 suíte) e varanda grill."}, {"q": "TORRE-U", "l": "901", "m": 74.0, "hidePrice": True, "t": "Apto 901 • 74 m² • 3 Dorms (1 Suíte) • 2 Vagas • Vista Aberta", "tipo": "Apartamento", "finalidade": "VENDA", "andar": 9, "quartos": 3, "suites": 1, "banheiros": 2, "vagas": 2, "pos": "9º Andar • Final 01 (Vista Aberta Nascente) • 2 Vagas", "p": "Pronto para Morar (Entregue Nov/2025) • Entrada 20% + 80% Financiamento Bancário. Atendimento Private sob consulta.", "v": 0, "va": 0, "customTitle": "Apartamento 901 (74 m²) 9º Andar — Horizon Residencial Vila Aviação", "customDesc": "Apartamento 901 (9º Andar, Final 01, 74 m²) com vista livre nascente e 2 vagas no Horizon Residencial Vila Aviação Bauru."}, {"q": "TORRE-U", "l": "1002", "m": 74.0, "hidePrice": True, "t": "Apto 1002 • 74 m² • ★ COM ARMÁRIOS PLANEJADOS • 2 Vagas", "tipo": "Apartamento", "finalidade": "VENDA", "andar": 10, "quartos": 3, "suites": 1, "banheiros": 2, "vagas": 2, "pos": "10º Andar • Final 02 (Esquina) • ★ Com Armários Planejados • 2 Vagas", "p": "Unidade Exclusiva com Armários Planejados • Pronto para Morar • Entrada 20% + 80% Financiamento. Atendimento Private sob consulta.", "v": 0, "va": 0, "customTitle": "Apartamento 1002 c/ Armários (74 m²) — Horizon Residencial Vila Aviação", "customDesc": "Apartamento 1002 (10º Andar, Final 02, 74 m²) exclusivo com armários planejados completos e 2 vagas no Horizon Residencial Vila Aviação."}, {"q": "TORRE-U", "l": "1302", "m": 74.0, "hidePrice": True, "t": "Apto 1302 • 74 m² • 3 Dorms (1 Suíte) • 2 Vagas • 13º Andar", "tipo": "Apartamento", "finalidade": "VENDA", "andar": 13, "quartos": 3, "suites": 1, "banheiros": 2, "vagas": 2, "pos": "13º Andar • Final 02 (Andar Alto / Vista Vila Aviação) • 2 Vagas", "p": "Pronto para Morar (Entregue Nov/2025) • Entrada 20% + 80% Financiamento Bancário. Atendimento Private sob consulta.", "v": 0, "va": 0, "customTitle": "Apartamento 1302 (74 m²) Andar Alto — Horizon Residencial Bauru", "customDesc": "Apartamento 1302 (13º Andar, Final 02, 74 m²) em andar alto com vista da Vila Aviação e 2 vagas no Horizon Residencial Bauru."}, {"q": "TORRE-U", "l": "1402", "m": 74.0, "hidePrice": True, "t": "Apto 1402 • 74 m² • 3 Dorms (1 Suíte) • 2 Vagas • 14º Andar", "tipo": "Apartamento", "finalidade": "VENDA", "andar": 14, "quartos": 3, "suites": 1, "banheiros": 2, "vagas": 2, "pos": "14º Andar • Final 02 (Andar Mais Alto / Vista Panorâmica) • 2 Vagas", "p": "Pronto para Morar (Entregue Nov/2025) • Entrada 20% + 80% Financiamento Bancário. Atendimento Private sob consulta.", "v": 0, "va": 0, "customTitle": "Apartamento 1402 (74 m²) Vista Panorâmica — Horizon Residencial Bauru", "customDesc": "Apartamento 1402 (14º Andar, Final 02, 74 m²) — unidade mais alta disponível no Horizon Residencial Vila Aviação com 2 vagas."}]
DEFAULT_LAUNCH_LOTS['guestierduplex'] = [{"q":"F1","l":"01","num":1,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":15.2,"y":11.4},{"q":"F1","l":"02","num":2,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":17.12,"y":12.4},{"q":"F1","l":"03","num":3,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":19.04,"y":13.4},{"q":"F1","l":"09","num":9,"fase":1,"entrega":"Jan/2027","m":200.0,"t":"Casa Duplex 200 m² (4 Suítes • 1 Master c/ Closet)","prod":"d200","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1560000,"va":1560000,"e":78000,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 78.000) + 3x R$ 26.000 obra + 36x pró-soluto R$ 5.135.86 + 80% Habite-se (R$ 1.248.000)","status":"ATIVO","mapStatus":"disponivel","x":30.56,"y":19.4},{"q":"F1","l":"13","num":13,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"RESERVADO","mapStatus":"reservado","x":38.23,"y":23.4},{"q":"F1","l":"15","num":15,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":42.07,"y":25.4},{"q":"F1","l":"16","num":16,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":43.99,"y":26.4},{"q":"F1","l":"59","num":59,"fase":1,"entrega":"Jan/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 70.200) + 3x R$ 23.400 obra + 36x pró-soluto R$ 4.622.28 + 80% Habite-se (R$ 1.123.200)","status":"ATIVO","mapStatus":"disponivel","x":37.1,"y":35.5},{"q":"F1","l":"66","num":66,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":23.3,"y":38.6},{"q":"F1","l":"68","num":68,"fase":1,"entrega":"Jan/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 70.200) + 3x R$ 23.400 obra + 36x pró-soluto R$ 4.622.28 + 80% Habite-se (R$ 1.123.200)","status":"ATIVO","mapStatus":"disponivel","x":20.1,"y":28.5},{"q":"F1","l":"71","num":71,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":18.6,"y":21.1},{"q":"F1","l":"72","num":72,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":16.5,"y":20.5},{"q":"F2","l":"18","num":18,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":47.83,"y":28.4},{"q":"F2","l":"19","num":19,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":49.75,"y":29.4},{"q":"F2","l":"20","num":20,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":51.67,"y":30.4},{"q":"F2","l":"21","num":21,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":53.59,"y":31.4},{"q":"F2","l":"22","num":22,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":55.51,"y":32.4},{"q":"F2","l":"23","num":23,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":57.43,"y":33.4},{"q":"F2","l":"24","num":24,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":59.35,"y":34.4},{"q":"F2","l":"50","num":50,"fase":2,"entrega":"Jul/2027","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":49140,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 49.140) + 9x R$ 8.190 obra + 30x pró-soluto R$ 4.724.75 + 75% Habite-se (R$ 737.100)","status":"ATIVO","mapStatus":"disponivel","x":60.35,"y":46.9},{"q":"F2","l":"51","num":51,"fase":2,"entrega":"Jul/2027","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":49140,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 49.140) + 9x R$ 8.190 obra + 30x pró-soluto R$ 4.724.75 + 75% Habite-se (R$ 737.100)","status":"ATIVO","mapStatus":"disponivel","x":58.45,"y":45.7},{"q":"F2","l":"52","num":52,"fase":2,"entrega":"Jul/2027","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":49140,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 49.140) + 9x R$ 8.190 obra + 30x pró-soluto R$ 4.724.75 + 75% Habite-se (R$ 737.100)","status":"ATIVO","mapStatus":"disponivel","x":56.56,"y":44.5},{"q":"F2","l":"53","num":53,"fase":2,"entrega":"Jul/2027","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":49140,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 49.140) + 9x R$ 8.190 obra + 30x pró-soluto R$ 4.724.75 + 75% Habite-se (R$ 737.100)","status":"ATIVO","mapStatus":"disponivel","x":54.67,"y":43.3},{"q":"F2","l":"55","num":55,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":50.88,"y":40.9},{"q":"F2","l":"57","num":57,"fase":2,"entrega":"Jul/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 62.400) + 9x R$ 10.400 obra + 30x pró-soluto R$ 5.999.68 + 75% Habite-se (R$ 936.000)","status":"ATIVO","mapStatus":"disponivel","x":47.09,"y":38.5},{"q":"F2","l":"58","num":58,"fase":2,"entrega":"Jul/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 62.400) + 9x R$ 10.400 obra + 30x pró-soluto R$ 5.999.68 + 75% Habite-se (R$ 936.000)","status":"ATIVO","mapStatus":"disponivel","x":45.2,"y":37.3},{"q":"F3","l":"26","num":26,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":63.19,"y":36.4},{"q":"F3","l":"29","num":29,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":68.94,"y":39.4},{"q":"F3","l":"32","num":32,"fase":3,"entrega":"Jan/2028","m":200.0,"t":"Casa Duplex 200 m² (4 Suítes • 1 Master c/ Closet)","prod":"d200","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1560000,"va":1560000,"e":117000,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 117.000) + 15x R$ 13.000 obra + 24x pró-soluto R$ 7.356.80 + 70% Habite-se (R$ 1.092.000)","status":"ATIVO","mapStatus":"disponivel","x":74.7,"y":42.4},{"q":"F3","l":"34","num":34,"fase":3,"entrega":"Jan/2028","m":200.0,"t":"Casa Duplex 200 m² (4 Suítes • 1 Master c/ Closet)","prod":"d200","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1560000,"va":1560000,"e":117000,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 117.000) + 15x R$ 13.000 obra + 24x pró-soluto R$ 7.356.80 + 70% Habite-se (R$ 1.092.000)","status":"ATIVO","mapStatus":"disponivel","x":78.54,"y":44.4},{"q":"F3","l":"35","num":35,"fase":3,"entrega":"Jan/2028","m":200.0,"t":"Casa Duplex 200 m² (4 Suítes • 1 Master c/ Closet)","prod":"d200","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1560000,"va":1560000,"e":117000,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 117.000) + 15x R$ 13.000 obra + 24x pró-soluto R$ 7.356.80 + 70% Habite-se (R$ 1.092.000)","status":"ATIVO","mapStatus":"disponivel","x":80.46,"y":45.4},{"q":"F3","l":"36","num":36,"fase":3,"entrega":"Jan/2028","m":200.0,"t":"Casa Duplex 200 m² (4 Suítes • 1 Master c/ Closet)","prod":"d200","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1560000,"va":1560000,"e":117000,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 117.000) + 15x R$ 13.000 obra + 24x pró-soluto R$ 7.356.80 + 70% Habite-se (R$ 1.092.000)","status":"ATIVO","mapStatus":"disponivel","x":82.38,"y":46.4},{"q":"F3","l":"38","num":38,"fase":3,"entrega":"Jan/2028","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":93600,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 93.600) + 15x R$ 10.400 obra + 24x pró-soluto R$ 5.885.44 + 70% Habite-se (R$ 873.600)","status":"ATIVO","mapStatus":"disponivel","x":84.4,"y":57.4},{"q":"F3","l":"39","num":39,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":82.1,"y":57.9},{"q":"F3","l":"40","num":40,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":79.9,"y":57.8},{"q":"F3","l":"41","num":41,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":77.8,"y":57.6},{"q":"F3","l":"42","num":42,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":75.6,"y":56.8},{"q":"F3","l":"43","num":43,"fase":3,"entrega":"Jan/2028","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":105300,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 105.300) + 15x R$ 11.700 obra + 24x pró-soluto R$ 6.621.12 + 70% Habite-se (R$ 982.800)","status":"ATIVO","mapStatus":"disponivel","x":73.6,"y":55.3},{"q":"F3","l":"44","num":44,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":71.71,"y":54.1},{"q":"F3","l":"46","num":46,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":67.92,"y":51.7},{"q":"F3","l":"49","num":49,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":62.24,"y":48.1}]
DEFAULT_LAUNCH_LOTS['terracota'] = [{"q":"A","l":"02","t":"LOTE RESIDENCIAL • MÓDULO I","m":412.87,"v":317619.61,"va":285857.65,"e":31761.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 285.857,65 • Entrada 10%: R$ 31.761,96 • 12x fixas R$ 23.821,47 • 36x INCC R$ 7.940,49 • 156x INCC R$ 1.832,42 • Black 36x s/ juros: R$ 4.411,38/mês + 2 anuais R$ 15.880,98 + dez/29 R$ 127.047,84","lat":-22.3975509,"lng":-49.0331315},{"q":"A","l":"03","t":"LOTE RESIDENCIAL • MÓDULO I","m":376.72,"v":289809.53,"va":260828.58,"e":28980.95,"p":"Módulo I (Fase I) • À vista (-10%): R$ 260.828,58 • Entrada 10%: R$ 28.980,95 • 12x fixas R$ 21.735,72 • 36x INCC R$ 7.245,24 • 156x INCC R$ 1.671,98 • Black 36x s/ juros: R$ 4.025,13/mês + 2 anuais R$ 14.490,48 + dez/29 R$ 115.923,81","lat":-22.3974507,"lng":-49.0331613},{"q":"A","l":"10","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":211556.66,"va":190401.0,"e":21155.67,"p":"Módulo I (Fase I) • À vista (-10%): R$ 190.401,00 • Entrada 10%: R$ 21.155,67 • 12x fixas R$ 15.866,75 • 36x INCC R$ 5.288,92 • 156x INCC R$ 1.220,52 • Black 36x s/ juros: R$ 2.938,29/mês + 2 anuais R$ 10.577,83 + dez/29 R$ 84.622,66","lat":-22.3970583,"lng":-49.0325488},{"q":"A","l":"11","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":211556.66,"va":190401.0,"e":21155.67,"p":"Módulo I (Fase I) • À vista (-10%): R$ 190.401,00 • Entrada 10%: R$ 21.155,67 • 12x fixas R$ 15.866,75 • 36x INCC R$ 5.288,92 • 156x INCC R$ 1.220,52 • Black 36x s/ juros: R$ 2.938,29/mês + 2 anuais R$ 10.577,83 + dez/29 R$ 84.622,66","lat":-22.3970339,"lng":-49.0324473},{"q":"A","l":"12","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":211556.66,"va":190401.0,"e":21155.67,"p":"Módulo I (Fase I) • À vista (-10%): R$ 190.401,00 • Entrada 10%: R$ 21.155,67 • 12x fixas R$ 15.866,75 • 36x INCC R$ 5.288,92 • 156x INCC R$ 1.220,52 • Black 36x s/ juros: R$ 2.938,29/mês + 2 anuais R$ 10.577,83 + dez/29 R$ 84.622,66","lat":-22.3970099,"lng":-49.0323452},{"q":"A","l":"13","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":211556.66,"va":190401.0,"e":21155.67,"p":"Módulo I (Fase I) • À vista (-10%): R$ 190.401,00 • Entrada 10%: R$ 21.155,67 • 12x fixas R$ 15.866,75 • 36x INCC R$ 5.288,92 • 156x INCC R$ 1.220,52 • Black 36x s/ juros: R$ 2.938,29/mês + 2 anuais R$ 10.577,83 + dez/29 R$ 84.622,66","lat":-22.3969861,"lng":-49.0322433},{"q":"A","l":"14","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":211556.66,"va":190401.0,"e":21155.67,"p":"Módulo I (Fase I) • À vista (-10%): R$ 190.401,00 • Entrada 10%: R$ 21.155,67 • 12x fixas R$ 15.866,75 • 36x INCC R$ 5.288,92 • 156x INCC R$ 1.220,52 • Black 36x s/ juros: R$ 2.938,29/mês + 2 anuais R$ 10.577,83 + dez/29 R$ 84.622,66","lat":-22.3969624,"lng":-49.0321418},{"q":"A","l":"16","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.43,"v":211887.46,"va":190698.71,"e":21188.75,"p":"Módulo I (Fase I) • À vista (-10%): R$ 190.698,71 • Entrada 10%: R$ 21.188,75 • 12x fixas R$ 15.891,56 • 36x INCC R$ 5.297,19 • 156x INCC R$ 1.222,43 • Black 36x s/ juros: R$ 2.942,88/mês + 2 anuais R$ 10.594,37 + dez/29 R$ 84.754,98","lat":-22.3969131,"lng":-49.0319384},{"q":"B","l":"05","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":211556.66,"va":190401.0,"e":21155.67,"p":"Módulo I (Fase I) • À vista (-10%): R$ 190.401,00 • Entrada 10%: R$ 21.155,67 • 12x fixas R$ 15.866,75 • 36x INCC R$ 5.288,92 • 156x INCC R$ 1.220,52 • Black 36x s/ juros: R$ 2.938,29/mês + 2 anuais R$ 10.577,83 + dez/29 R$ 84.622,66","lat":-22.3965441,"lng":-49.0313168},{"q":"B","l":"07","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":211556.66,"va":190401.0,"e":21155.67,"p":"Módulo I (Fase I) • À vista (-10%): R$ 190.401,00 • Entrada 10%: R$ 21.155,67 • 12x fixas R$ 15.866,75 • 36x INCC R$ 5.288,92 • 156x INCC R$ 1.220,52 • Black 36x s/ juros: R$ 2.938,29/mês + 2 anuais R$ 10.577,83 + dez/29 R$ 84.622,66","lat":-22.3964197,"lng":-49.0311553},{"q":"B","l":"09","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":211556.66,"va":190401.0,"e":21155.67,"p":"Módulo I (Fase I) • À vista (-10%): R$ 190.401,00 • Entrada 10%: R$ 21.155,67 • 12x fixas R$ 15.866,75 • 36x INCC R$ 5.288,92 • 156x INCC R$ 1.220,52 • Black 36x s/ juros: R$ 2.938,29/mês + 2 anuais R$ 10.577,83 + dez/29 R$ 84.622,66","lat":-22.3962952,"lng":-49.0309938},{"q":"B","l":"10","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":211556.66,"va":190401.0,"e":21155.67,"p":"Módulo I (Fase I) • À vista (-10%): R$ 190.401,00 • Entrada 10%: R$ 21.155,67 • 12x fixas R$ 15.866,75 • 36x INCC R$ 5.288,92 • 156x INCC R$ 1.220,52 • Black 36x s/ juros: R$ 2.938,29/mês + 2 anuais R$ 10.577,83 + dez/29 R$ 84.622,66","lat":-22.3962329,"lng":-49.0309131},{"q":"B","l":"11","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":211556.66,"va":190401.0,"e":21155.67,"p":"Módulo I (Fase I) • À vista (-10%): R$ 190.401,00 • Entrada 10%: R$ 21.155,67 • 12x fixas R$ 15.866,75 • 36x INCC R$ 5.288,92 • 156x INCC R$ 1.220,52 • Black 36x s/ juros: R$ 2.938,29/mês + 2 anuais R$ 10.577,83 + dez/29 R$ 84.622,66","lat":-22.396171,"lng":-49.0308321},{"q":"B","l":"12","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":211556.66,"va":190401.0,"e":21155.67,"p":"Módulo I (Fase I) • À vista (-10%): R$ 190.401,00 • Entrada 10%: R$ 21.155,67 • 12x fixas R$ 15.866,75 • 36x INCC R$ 5.288,92 • 156x INCC R$ 1.220,52 • Black 36x s/ juros: R$ 2.938,29/mês + 2 anuais R$ 10.577,83 + dez/29 R$ 84.622,66","lat":-22.3961044,"lng":-49.0307453},{"q":"B","l":"14","t":"LOTE RESIDENCIAL • MÓDULO I","m":500.0,"v":384648.46,"va":346183.62,"e":38464.85,"p":"Módulo I (Fase I) • À vista (-10%): R$ 346.183,62 • Entrada 10%: R$ 38.464,85 • 12x fixas R$ 28.848,63 • 36x INCC R$ 9.616,21 • 156x INCC R$ 2.219,13 • Black 36x s/ juros: R$ 5.342,34/mês + 2 anuais R$ 19.232,42 + dez/29 R$ 153.859,39","lat":-22.395891,"lng":-49.0305252},{"q":"D","l":"06","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3995343,"lng":-49.0329765},{"q":"D","l":"07","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3995685,"lng":-49.0328675},{"q":"D","l":"08","t":"LOTE RESIDENCIAL • MÓDULO I","m":326.8,"v":298825.48,"va":268942.93,"e":29882.55,"p":"Módulo I (Fase I) • À vista (-10%): R$ 268.942,93 • Entrada 10%: R$ 29.882,55 • 12x fixas R$ 22.411,91 • 36x INCC R$ 7.470,64 • 156x INCC R$ 1.723,99 • Black 36x s/ juros: R$ 4.150,35/mês + 2 anuais R$ 14.941,27 + dez/29 R$ 119.530,19","lat":-22.3997243,"lng":-49.0328742},{"q":"D","l":"09","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":251459.64,"va":226313.67,"e":25145.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 226.313,67 • Entrada 10%: R$ 25.145,96 • 12x fixas R$ 18.859,47 • 36x INCC R$ 6.286,49 • 156x INCC R$ 1.450,73 • Black 36x s/ juros: R$ 3.492,49/mês + 2 anuais R$ 12.572,98 + dez/29 R$ 100.583,86","lat":-22.3996356,"lng":-49.0327544},{"q":"D","l":"10","t":"LOTE RESIDENCIAL • MÓDULO I","m":327.2,"v":299191.25,"va":269272.12,"e":29919.12,"p":"Módulo I (Fase I) • À vista (-10%): R$ 269.272,12 • Entrada 10%: R$ 29.919,12 • 12x fixas R$ 22.439,34 • 36x INCC R$ 7.479,78 • 156x INCC R$ 1.726,10 • Black 36x s/ juros: R$ 4.155,43/mês + 2 anuais R$ 14.959,56 + dez/29 R$ 119.676,50","lat":-22.3996596,"lng":-49.0325916},{"q":"D","l":"11","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3995292,"lng":-49.0326521},{"q":"D","l":"12","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3994648,"lng":-49.0327444},{"q":"D","l":"13","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3993929,"lng":-49.0328097},{"q":"D","l":"14","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3993215,"lng":-49.0328813},{"q":"D","l":"15","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3992508,"lng":-49.0329533},{"q":"D","l":"16","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3991993,"lng":-49.0330406},{"q":"D","l":"17","t":"LOTE RESIDENCIAL • MÓDULO I","m":322.42,"v":294820.44,"va":265338.39,"e":29482.04,"p":"Módulo I (Fase I) • À vista (-10%): R$ 265.338,39 • Entrada 10%: R$ 29.482,04 • 12x fixas R$ 22.111,53 • 36x INCC R$ 7.370,51 • 156x INCC R$ 1.700,89 • Black 36x s/ juros: R$ 4.094,73/mês + 2 anuais R$ 14.741,02 + dez/29 R$ 117.928,17","lat":-22.3990816,"lng":-49.0330564},{"q":"D","l":"18","t":"LOTE RESIDENCIAL • MÓDULO I","m":280.0,"v":256031.62,"va":230428.46,"e":25603.16,"p":"Módulo I (Fase I) • À vista (-10%): R$ 230.428,46 • Entrada 10%: R$ 25.603,16 • 12x fixas R$ 19.202,37 • 36x INCC R$ 6.400,79 • 156x INCC R$ 1.477,11 • Black 36x s/ juros: R$ 3.555,99/mês + 2 anuais R$ 12.801,58 + dez/29 R$ 102.412,65","lat":-22.3991333,"lng":-49.0331633},{"q":"E","l":"03","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3989342,"lng":-49.0327106},{"q":"E","l":"06","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3991861,"lng":-49.0325445},{"q":"E","l":"07","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3992574,"lng":-49.0324729},{"q":"E","l":"08","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3993287,"lng":-49.0324013},{"q":"E","l":"09","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3994311,"lng":-49.0323183},{"q":"E","l":"10","t":"LOTE RESIDENCIAL • MÓDULO I","m":301.21,"v":275426.02,"va":247883.42,"e":27542.6,"p":"Módulo I (Fase I) • À vista (-10%): R$ 247.883,42 • Entrada 10%: R$ 27.542,60 • 12x fixas R$ 20.656,95 • 36x INCC R$ 6.885,65 • 156x INCC R$ 1.589,00 • Black 36x s/ juros: R$ 3.825,36/mês + 2 anuais R$ 13.771,30 + dez/29 R$ 110.170,41","lat":-22.3994227,"lng":-49.0321558},{"q":"E","l":"12","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.399268,"lng":-49.0321818},{"q":"E","l":"13","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3991768,"lng":-49.0322277},{"q":"E","l":"14","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3991056,"lng":-49.0322989},{"q":"E","l":"16","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3989634,"lng":-49.032443},{"q":"E","l":"17","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3988931,"lng":-49.0325151},{"q":"E","l":"18","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.07,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,07 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3988426,"lng":-49.0326046},{"q":"F","l":"01","t":"LOTE RESIDENCIAL • MÓDULO I","m":381.13,"v":348504.76,"va":313654.28,"e":34850.48,"p":"Módulo I (Fase I) • À vista (-10%): R$ 313.654,28 • Entrada 10%: R$ 34.850,48 • 12x fixas R$ 26.137,86 • 36x INCC R$ 8.712,62 • 156x INCC R$ 2.010,60 • Black 36x s/ juros: R$ 4.840,34/mês + 2 anuais R$ 17.425,24 + dez/29 R$ 139.401,90","lat":-22.3980869,"lng":-49.032494},{"q":"F","l":"02","t":"LOTE RESIDENCIAL • MÓDULO I","m":350.35,"v":320359.58,"va":288323.62,"e":32035.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 288.323,62 • Entrada 10%: R$ 32.035,96 • 12x fixas R$ 24.026,97 • 36x INCC R$ 8.008,99 • 156x INCC R$ 1.848,23 • Black 36x s/ juros: R$ 4.449,44/mês + 2 anuais R$ 16.017,98 + dez/29 R$ 128.143,83","lat":-22.3982295,"lng":-49.0325242},{"q":"F","l":"06","t":"LOTE RESIDENCIAL • MÓDULO I","m":312.5,"v":261870.03,"va":235683.03,"e":26187.0,"p":"Módulo I (Fase I) • À vista (-10%): R$ 235.683,03 • Entrada 10%: R$ 26.187,00 • 12x fixas R$ 19.640,25 • 36x INCC R$ 6.546,75 • 156x INCC R$ 1.510,79 • Black 36x s/ juros: R$ 3.637,08/mês + 2 anuais R$ 13.093,50 + dez/29 R$ 104.748,01","lat":-22.3986705,"lng":-49.0322639},{"q":"F","l":"09","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.39889,"lng":-49.0320419},{"q":"F","l":"12","t":"LOTE RESIDENCIAL • MÓDULO I","m":304.46,"v":278397.82,"va":250558.04,"e":27839.78,"p":"Módulo I (Fase I) • À vista (-10%): R$ 250.558,04 • Entrada 10%: R$ 27.839,78 • 12x fixas R$ 20.879,84 • 36x INCC R$ 6.959,95 • 156x INCC R$ 1.606,14 • Black 36x s/ juros: R$ 3.866,64/mês + 2 anuais R$ 13.919,89 + dez/29 R$ 111.359,13","lat":-22.3991423,"lng":-49.03186},{"q":"F","l":"13","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":251459.64,"va":226313.67,"e":25145.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 226.313,67 • Entrada 10%: R$ 25.145,96 • 12x fixas R$ 18.859,47 • 36x INCC R$ 6.286,49 • 156x INCC R$ 1.450,73 • Black 36x s/ juros: R$ 3.492,49/mês + 2 anuais R$ 12.572,98 + dez/29 R$ 100.583,86","lat":-22.3990866,"lng":-49.0317037},{"q":"F","l":"14","t":"LOTE RESIDENCIAL • MÓDULO I","m":281.09,"v":257028.32,"va":231325.49,"e":25702.83,"p":"Módulo I (Fase I) • À vista (-10%): R$ 231.325,49 • Entrada 10%: R$ 25.702,83 • 12x fixas R$ 19.277,12 • 36x INCC R$ 6.425,71 • 156x INCC R$ 1.482,86 • Black 36x s/ juros: R$ 3.569,84/mês + 2 anuais R$ 12.851,42 + dez/29 R$ 102.811,33","lat":-22.3990185,"lng":-49.031615},{"q":"F","l":"16","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3988941,"lng":-49.0317515},{"q":"F","l":"18","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3987382,"lng":-49.0318679},{"q":"F","l":"19","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3986671,"lng":-49.0319398},{"q":"F","l":"20","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3985959,"lng":-49.0320117},{"q":"F","l":"21","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.398525,"lng":-49.0320835},{"q":"F","l":"22","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3984549,"lng":-49.0321561},{"q":"F","l":"23","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3983834,"lng":-49.0322279},{"q":"F","l":"24","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3983139,"lng":-49.032302},{"q":"F","l":"25","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.398235,"lng":-49.0323772},{"q":"G","l":"01","t":"LOTE RESIDENCIAL • MÓDULO I","m":320.68,"v":293229.38,"va":263906.44,"e":29322.94,"p":"Módulo I (Fase I) • À vista (-10%): R$ 263.906,44 • Entrada 10%: R$ 29.322,94 • 12x fixas R$ 21.992,20 • 36x INCC R$ 7.330,73 • 156x INCC R$ 1.691,71 • Black 36x s/ juros: R$ 4.072,63/mês + 2 anuais R$ 14.661,47 + dez/29 R$ 117.291,75","lat":-22.3974885,"lng":-49.0327438},{"q":"G","l":"02","t":"LOTE RESIDENCIAL • MÓDULO I","m":290.0,"v":265175.62,"va":238658.06,"e":26517.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 238.658,06 • Entrada 10%: R$ 26.517,56 • 12x fixas R$ 19.888,17 • 36x INCC R$ 6.629,39 • 156x INCC R$ 1.529,86 • Black 36x s/ juros: R$ 3.682,99/mês + 2 anuais R$ 13.258,78 + dez/29 R$ 106.070,25","lat":-22.3973691,"lng":-49.0326396},{"q":"G","l":"03","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3974941,"lng":-49.0325674},{"q":"G","l":"10","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3980272,"lng":-49.0321134},{"q":"G","l":"11","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3980984,"lng":-49.0320416},{"q":"G","l":"12","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3981694,"lng":-49.0319694},{"q":"G","l":"13","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3982407,"lng":-49.0318978},{"q":"G","l":"14","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3983113,"lng":-49.0318248},{"q":"G","l":"15","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3983827,"lng":-49.0317534},{"q":"G","l":"16","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3984539,"lng":-49.0316816},{"q":"G","l":"17","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.398525,"lng":-49.0316101},{"q":"G","l":"18","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.398596,"lng":-49.0315379},{"q":"G","l":"19","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3986586,"lng":-49.031461},{"q":"G","l":"20","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3986943,"lng":-49.0313543},{"q":"G","l":"21","t":"LOTE RESIDENCIAL • MÓDULO I","m":304.46,"v":278397.82,"va":250558.04,"e":27839.78,"p":"Módulo I (Fase I) • À vista (-10%): R$ 250.558,04 • Entrada 10%: R$ 27.839,78 • 12x fixas R$ 20.879,84 • 36x INCC R$ 6.959,95 • 156x INCC R$ 1.606,14 • Black 36x s/ juros: R$ 3.866,64/mês + 2 anuais R$ 13.919,89 + dez/29 R$ 111.359,13","lat":-22.3988494,"lng":-49.0313545},{"q":"G","l":"22","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":251459.64,"va":226313.67,"e":25145.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 226.313,67 • Entrada 10%: R$ 25.145,96 • 12x fixas R$ 18.859,47 • 36x INCC R$ 6.286,49 • 156x INCC R$ 1.450,73 • Black 36x s/ juros: R$ 3.492,49/mês + 2 anuais R$ 12.572,98 + dez/29 R$ 100.583,86","lat":-22.3987934,"lng":-49.0312017},{"q":"G","l":"23","t":"LOTE RESIDENCIAL • MÓDULO I","m":281.09,"v":257028.32,"va":231325.49,"e":25702.83,"p":"Módulo I (Fase I) • À vista (-10%): R$ 231.325,49 • Entrada 10%: R$ 25.702,83 • 12x fixas R$ 19.277,12 • 36x INCC R$ 6.425,71 • 156x INCC R$ 1.482,86 • Black 36x s/ juros: R$ 3.569,84/mês + 2 anuais R$ 12.851,42 + dez/29 R$ 102.811,33","lat":-22.3987262,"lng":-49.0311128},{"q":"G","l":"24","t":"LOTE RESIDENCIAL • MÓDULO I","m":304.45,"v":278388.67,"va":250549.8,"e":27838.87,"p":"Módulo I (Fase I) • À vista (-10%): R$ 250.549,80 • Entrada 10%: R$ 27.838,87 • 12x fixas R$ 20.879,15 • 36x INCC R$ 6.959,72 • 156x INCC R$ 1.606,09 • Black 36x s/ juros: R$ 3.866,51/mês + 2 anuais R$ 13.919,43 + dez/29 R$ 111.355,47","lat":-22.3986397,"lng":-49.0310749},{"q":"G","l":"42","t":"LOTE RESIDENCIAL • MÓDULO I","m":303.43,"v":277456.0,"va":249710.4,"e":27745.6,"p":"Módulo I (Fase I) • À vista (-10%): R$ 249.710,40 • Entrada 10%: R$ 27.745,60 • 12x fixas R$ 20.809,20 • 36x INCC R$ 6.936,40 • 156x INCC R$ 1.600,71 • Black 36x s/ juros: R$ 3.853,56/mês + 2 anuais R$ 13.872,80 + dez/29 R$ 110.982,40","lat":-22.397385,"lng":-49.0324874},{"q":"G","l":"43","t":"LOTE RESIDENCIAL • MÓDULO I","m":284.57,"v":260210.43,"va":234189.39,"e":26021.04,"p":"Módulo I (Fase I) • À vista (-10%): R$ 234.189,39 • Entrada 10%: R$ 26.021,04 • 12x fixas R$ 19.515,78 • 36x INCC R$ 6.505,26 • 156x INCC R$ 1.501,21 • Black 36x s/ juros: R$ 3.614,03/mês + 2 anuais R$ 13.010,52 + dez/29 R$ 104.084,17","lat":-22.3973408,"lng":-49.0323997},{"q":"H","l":"02","t":"LOTE RESIDENCIAL • MÓDULO I","m":290.0,"v":265175.62,"va":238658.06,"e":26517.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 238.658,06 • Entrada 10%: R$ 26.517,56 • 12x fixas R$ 19.888,17 • 36x INCC R$ 6.629,39 • 156x INCC R$ 1.529,86 • Black 36x s/ juros: R$ 3.682,99/mês + 2 anuais R$ 13.258,78 + dez/29 R$ 106.070,25","lat":-22.3972168,"lng":-49.0319926},{"q":"H","l":"03","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3973432,"lng":-49.0319206},{"q":"H","l":"04","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3974453,"lng":-49.0318892},{"q":"H","l":"05","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3975196,"lng":-49.0318249},{"q":"H","l":"06","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3975912,"lng":-49.0317538},{"q":"H","l":"07","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3976619,"lng":-49.0316811},{"q":"H","l":"09","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3978044,"lng":-49.0315376},{"q":"H","l":"20","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":251459.64,"va":226313.67,"e":25145.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 226.313,67 • Entrada 10%: R$ 25.145,96 • 12x fixas R$ 18.859,47 • 36x INCC R$ 6.286,49 • 156x INCC R$ 1.450,73 • Black 36x s/ juros: R$ 3.492,49/mês + 2 anuais R$ 12.572,98 + dez/29 R$ 100.583,86","lat":-22.3984994,"lng":-49.0306974},{"q":"H","l":"21","t":"LOTE RESIDENCIAL • MÓDULO I","m":281.09,"v":257028.32,"va":231325.49,"e":25702.83,"p":"Módulo I (Fase I) • À vista (-10%): R$ 231.325,49 • Entrada 10%: R$ 25.702,83 • 12x fixas R$ 19.277,12 • 36x INCC R$ 6.425,71 • 156x INCC R$ 1.482,86 • Black 36x s/ juros: R$ 3.569,84/mês + 2 anuais R$ 12.851,42 + dez/29 R$ 102.811,33","lat":-22.3984306,"lng":-49.030608},{"q":"H","l":"37","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":230445.64,"va":207401.08,"e":23044.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 207.401,08 • Entrada 10%: R$ 23.044,56 • 12x fixas R$ 17.283,42 • 36x INCC R$ 5.761,14 • 156x INCC R$ 1.329,49 • Black 36x s/ juros: R$ 3.200,63/mês + 2 anuais R$ 11.522,28 + dez/29 R$ 92.178,26","lat":-22.3973207,"lng":-49.0317404},{"q":"H","l":"38","t":"LOTE RESIDENCIAL • MÓDULO I","m":305.83,"v":279650.55,"va":251685.5,"e":27965.06,"p":"Módulo I (Fase I) • À vista (-10%): R$ 251.685,50 • Entrada 10%: R$ 27.965,06 • 12x fixas R$ 20.973,79 • 36x INCC R$ 6.991,26 • 156x INCC R$ 1.613,37 • Black 36x s/ juros: R$ 3.884,04/mês + 2 anuais R$ 13.982,53 + dez/29 R$ 111.860,22","lat":-22.3972342,"lng":-49.0318405},{"q":"H","l":"39","t":"LOTE RESIDENCIAL • MÓDULO I","m":287.63,"v":263008.5,"va":236707.65,"e":26300.85,"p":"Módulo I (Fase I) • À vista (-10%): R$ 236.707,65 • Entrada 10%: R$ 26.300,85 • 12x fixas R$ 19.725,64 • 36x INCC R$ 6.575,21 • 156x INCC R$ 1.517,36 • Black 36x s/ juros: R$ 3.652,90/mês + 2 anuais R$ 13.150,42 + dez/29 R$ 105.203,40","lat":-22.3971882,"lng":-49.0317518},{"q":"I","l":"02","t":"LOTE RESIDENCIAL • MÓDULO I","m":290.0,"v":266226.63,"va":239603.96,"e":26622.66,"p":"Módulo I (Fase I) • À vista (-10%): R$ 239.603,96 • Entrada 10%: R$ 26.622,66 • 12x fixas R$ 19.967,00 • 36x INCC R$ 6.655,67 • 156x INCC R$ 1.535,92 • Black 36x s/ juros: R$ 3.697,59/mês + 2 anuais R$ 13.311,33 + dez/29 R$ 106.490,65","lat":-22.3969778,"lng":-49.0313963},{"q":"I","l":"19","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":251459.64,"va":226313.67,"e":25145.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 226.313,67 • Entrada 10%: R$ 25.145,96 • 12x fixas R$ 18.859,47 • 36x INCC R$ 6.286,49 • 156x INCC R$ 1.450,73 • Black 36x s/ juros: R$ 3.492,49/mês + 2 anuais R$ 12.572,98 + dez/29 R$ 100.583,86","lat":-22.398205,"lng":-49.0301981},{"q":"I","l":"20","t":"LOTE RESIDENCIAL • MÓDULO I","m":287.0,"v":262432.41,"va":236189.16,"e":26243.24,"p":"Módulo I (Fase I) • À vista (-10%): R$ 236.189,16 • Entrada 10%: R$ 26.243,24 • 12x fixas R$ 19.682,43 • 36x INCC R$ 6.560,81 • 156x INCC R$ 1.514,03 • Black 36x s/ juros: R$ 3.644,89/mês + 2 anuais R$ 13.121,62 + dez/29 R$ 104.972,96","lat":-22.3981371,"lng":-49.0301085},{"q":"I","l":"22","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":238709.57,"va":214838.61,"e":23870.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 214.838,61 • Entrada 10%: R$ 23.870,96 • 12x fixas R$ 17.903,22 • 36x INCC R$ 5.967,74 • 156x INCC R$ 1.377,17 • Black 36x s/ juros: R$ 3.315,41/mês + 2 anuais R$ 11.935,48 + dez/29 R$ 95.483,83","lat":-22.3980116,"lng":-49.0302473},{"q":"I","l":"34","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":238709.57,"va":214838.61,"e":23870.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 214.838,61 • Entrada 10%: R$ 23.870,96 • 12x fixas R$ 17.903,22 • 36x INCC R$ 5.967,74 • 156x INCC R$ 1.377,17 • Black 36x s/ juros: R$ 3.315,41/mês + 2 anuais R$ 11.935,48 + dez/29 R$ 95.483,83","lat":-22.3971416,"lng":-49.0310795},{"q":"I","l":"35","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":238709.57,"va":214838.61,"e":23870.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 214.838,61 • Entrada 10%: R$ 23.870,96 • 12x fixas R$ 17.903,22 • 36x INCC R$ 5.967,74 • 156x INCC R$ 1.377,17 • Black 36x s/ juros: R$ 3.315,41/mês + 2 anuais R$ 11.935,48 + dez/29 R$ 95.483,83","lat":-22.3970714,"lng":-49.0311519},{"q":"I","l":"36","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":238709.57,"va":214838.61,"e":23870.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 214.838,61 • Entrada 10%: R$ 23.870,96 • 12x fixas R$ 17.903,22 • 36x INCC R$ 5.967,74 • 156x INCC R$ 1.377,17 • Black 36x s/ juros: R$ 3.315,41/mês + 2 anuais R$ 11.935,48 + dez/29 R$ 95.483,83","lat":-22.3970212,"lng":-49.031245},{"q":"I","l":"37","t":"LOTE RESIDENCIAL • MÓDULO I","m":320.0,"v":292607.58,"va":263346.82,"e":29260.76,"p":"Módulo I (Fase I) • À vista (-10%): R$ 263.346,82 • Entrada 10%: R$ 29.260,76 • 12x fixas R$ 21.945,57 • 36x INCC R$ 7.315,19 • 156x INCC R$ 1.688,12 • Black 36x s/ juros: R$ 4.063,99/mês + 2 anuais R$ 14.630,38 + dez/29 R$ 117.043,03","lat":-22.3969049,"lng":-49.0312596},{"q":"J","l":"01","t":"LOTE RESIDENCIAL • MÓDULO I","m":337.3,"v":308426.67,"va":277584.01,"e":30842.67,"p":"Módulo I (Fase I) • À vista (-10%): R$ 277.584,01 • Entrada 10%: R$ 30.842,67 • 12x fixas R$ 23.132,00 • 36x INCC R$ 7.710,67 • 156x INCC R$ 1.779,38 • Black 36x s/ juros: R$ 4.283,70/mês + 2 anuais R$ 15.421,33 + dez/29 R$ 123.370,67","lat":-22.3966893,"lng":-49.0310595},{"q":"J","l":"05","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":238709.57,"va":214838.61,"e":23870.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 214.838,61 • Entrada 10%: R$ 23.870,96 • 12x fixas R$ 17.903,22 • 36x INCC R$ 5.967,74 • 156x INCC R$ 1.377,17 • Black 36x s/ juros: R$ 3.315,41/mês + 2 anuais R$ 11.935,48 + dez/29 R$ 95.483,83","lat":-22.3969817,"lng":-49.0307685},{"q":"J","l":"06","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":238709.57,"va":214838.61,"e":23870.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 214.838,61 • Entrada 10%: R$ 23.870,96 • 12x fixas R$ 17.903,22 • 36x INCC R$ 5.967,74 • 156x INCC R$ 1.377,17 • Black 36x s/ juros: R$ 3.315,41/mês + 2 anuais R$ 11.935,48 + dez/29 R$ 95.483,83","lat":-22.3970522,"lng":-49.0306956},{"q":"J","l":"07","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":238709.57,"va":214838.61,"e":23870.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 214.838,61 • Entrada 10%: R$ 23.870,96 • 12x fixas R$ 17.903,22 • 36x INCC R$ 5.967,74 • 156x INCC R$ 1.377,17 • Black 36x s/ juros: R$ 3.315,41/mês + 2 anuais R$ 11.935,48 + dez/29 R$ 95.483,83","lat":-22.3971234,"lng":-49.0306237},{"q":"K","l":"01","t":"LOTE RESIDENCIAL • MÓDULO I","m":302.42,"v":276532.45,"va":248879.21,"e":27653.25,"p":"Módulo I (Fase I) • À vista (-10%): R$ 248.879,21 • Entrada 10%: R$ 27.653,25 • 12x fixas R$ 20.739,93 • 36x INCC R$ 6.913,31 • 156x INCC R$ 1.595,38 • Black 36x s/ juros: R$ 3.840,73/mês + 2 anuais R$ 13.826,62 + dez/29 R$ 110.612,98","lat":-22.3963383,"lng":-49.0306126},{"q":"K","l":"26","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":275070.86,"va":247563.78,"e":27507.09,"p":"Módulo I (Fase I) • À vista (-10%): R$ 247.563,78 • Entrada 10%: R$ 27.507,09 • 12x fixas R$ 20.630,31 • 36x INCC R$ 6.876,77 • 156x INCC R$ 1.586,95 • Black 36x s/ juros: R$ 3.820,43/mês + 2 anuais R$ 13.753,54 + dez/29 R$ 110.028,35","lat":-22.3972038,"lng":-49.0294154},{"q":"K","l":"27","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":275070.86,"va":247563.78,"e":27507.09,"p":"Módulo I (Fase I) • À vista (-10%): R$ 247.563,78 • Entrada 10%: R$ 27.507,09 • 12x fixas R$ 20.630,31 • 36x INCC R$ 6.876,77 • 156x INCC R$ 1.586,95 • Black 36x s/ juros: R$ 3.820,43/mês + 2 anuais R$ 13.753,54 + dez/29 R$ 110.028,35","lat":-22.3971319,"lng":-49.0294866},{"q":"K","l":"28","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":275070.86,"va":247563.78,"e":27507.09,"p":"Módulo I (Fase I) • À vista (-10%): R$ 247.563,78 • Entrada 10%: R$ 27.507,09 • 12x fixas R$ 20.630,31 • 36x INCC R$ 6.876,77 • 156x INCC R$ 1.586,95 • Black 36x s/ juros: R$ 3.820,43/mês + 2 anuais R$ 13.753,54 + dez/29 R$ 110.028,35","lat":-22.3970609,"lng":-49.0295588},{"q":"K","l":"29","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":275070.86,"va":247563.78,"e":27507.09,"p":"Módulo I (Fase I) • À vista (-10%): R$ 247.563,78 • Entrada 10%: R$ 27.507,09 • 12x fixas R$ 20.630,31 • 36x INCC R$ 6.876,77 • 156x INCC R$ 1.586,95 • Black 36x s/ juros: R$ 3.820,43/mês + 2 anuais R$ 13.753,54 + dez/29 R$ 110.028,35","lat":-22.3969896,"lng":-49.0296304},{"q":"K","l":"30","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":275070.86,"va":247563.78,"e":27507.09,"p":"Módulo I (Fase I) • À vista (-10%): R$ 247.563,78 • Entrada 10%: R$ 27.507,09 • 12x fixas R$ 20.630,31 • 36x INCC R$ 6.876,77 • 156x INCC R$ 1.586,95 • Black 36x s/ juros: R$ 3.820,43/mês + 2 anuais R$ 13.753,54 + dez/29 R$ 110.028,35","lat":-22.3969192,"lng":-49.0297025},{"q":"K","l":"32","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":238709.57,"va":214838.61,"e":23870.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 214.838,61 • Entrada 10%: R$ 23.870,96 • 12x fixas R$ 17.903,22 • 36x INCC R$ 5.967,74 • 156x INCC R$ 1.377,17 • Black 36x s/ juros: R$ 3.315,41/mês + 2 anuais R$ 11.935,48 + dez/29 R$ 95.483,83","lat":-22.396777,"lng":-49.029847},{"q":"K","l":"37","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":238709.57,"va":214838.61,"e":23870.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 214.838,61 • Entrada 10%: R$ 23.870,96 • 12x fixas R$ 17.903,22 • 36x INCC R$ 5.967,74 • 156x INCC R$ 1.377,17 • Black 36x s/ juros: R$ 3.315,41/mês + 2 anuais R$ 11.935,48 + dez/29 R$ 95.483,83","lat":-22.3964212,"lng":-49.0302064},{"q":"K","l":"40","t":"LOTE RESIDENCIAL • MÓDULO I","m":338.93,"v":309917.15,"va":278925.44,"e":30991.72,"p":"Módulo I (Fase I) • À vista (-10%): R$ 278.925,44 • Entrada 10%: R$ 30.991,72 • 12x fixas R$ 23.243,79 • 36x INCC R$ 7.747,93 • 156x INCC R$ 1.787,98 • Black 36x s/ juros: R$ 4.304,40/mês + 2 anuais R$ 15.495,86 + dez/29 R$ 123.966,86","lat":-22.3962033,"lng":-49.0304307},{"q":"L","l":"01","t":"LOTE RESIDENCIAL • MÓDULO I","m":500.0,"v":457199.33,"va":411479.4,"e":45719.93,"p":"Módulo I (Fase I) • À vista (-10%): R$ 411.479,40 • Entrada 10%: R$ 45.719,93 • 12x fixas R$ 34.289,95 • 36x INCC R$ 11.429,98 • 156x INCC R$ 2.637,69 • Black 36x s/ juros: R$ 6.349,99/mês + 2 anuais R$ 22.859,97 + dez/29 R$ 182.879,73","lat":-22.3958722,"lng":-49.0302625},{"q":"L","l":"02","t":"LOTE RESIDENCIAL • MÓDULO I","m":400.0,"v":365759.49,"va":329183.54,"e":36575.95,"p":"Módulo I (Fase I) • À vista (-10%): R$ 329.183,54 • Entrada 10%: R$ 36.575,95 • 12x fixas R$ 27.431,96 • 36x INCC R$ 9.143,99 • 156x INCC R$ 2.110,15 • Black 36x s/ juros: R$ 5.079,99/mês + 2 anuais R$ 18.287,97 + dez/29 R$ 146.303,79","lat":-22.3960036,"lng":-49.0301663},{"q":"L","l":"09","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":238709.57,"va":214838.61,"e":23870.96,"p":"Módulo I (Fase I) • À vista (-10%): R$ 214.838,61 • Entrada 10%: R$ 23.870,96 • 12x fixas R$ 17.903,22 • 36x INCC R$ 5.967,74 • 156x INCC R$ 1.377,17 • Black 36x s/ juros: R$ 3.315,41/mês + 2 anuais R$ 11.935,48 + dez/29 R$ 95.483,83","lat":-22.3965242,"lng":-49.0296281},{"q":"L","l":"10","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":275070.86,"va":247563.78,"e":27507.09,"p":"Módulo I (Fase I) • À vista (-10%): R$ 247.563,78 • Entrada 10%: R$ 27.507,09 • 12x fixas R$ 20.630,31 • 36x INCC R$ 6.876,77 • 156x INCC R$ 1.586,95 • Black 36x s/ juros: R$ 3.820,43/mês + 2 anuais R$ 13.753,54 + dez/29 R$ 110.028,35","lat":-22.3965958,"lng":-49.0295563},{"q":"L","l":"11","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":275070.86,"va":247563.78,"e":27507.09,"p":"Módulo I (Fase I) • À vista (-10%): R$ 247.563,78 • Entrada 10%: R$ 27.507,09 • 12x fixas R$ 20.630,31 • 36x INCC R$ 6.876,77 • 156x INCC R$ 1.586,95 • Black 36x s/ juros: R$ 3.820,43/mês + 2 anuais R$ 13.753,54 + dez/29 R$ 110.028,35","lat":-22.3966651,"lng":-49.0294831},{"q":"L","l":"12","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":275070.86,"va":247563.78,"e":27507.09,"p":"Módulo I (Fase I) • À vista (-10%): R$ 247.563,78 • Entrada 10%: R$ 27.507,09 • 12x fixas R$ 20.630,31 • 36x INCC R$ 6.876,77 • 156x INCC R$ 1.586,95 • Black 36x s/ juros: R$ 3.820,43/mês + 2 anuais R$ 13.753,54 + dez/29 R$ 110.028,35","lat":-22.3967362,"lng":-49.0294123},{"q":"L","l":"13","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":275070.86,"va":247563.78,"e":27507.09,"p":"Módulo I (Fase I) • À vista (-10%): R$ 247.563,78 • Entrada 10%: R$ 27.507,09 • 12x fixas R$ 20.630,31 • 36x INCC R$ 6.876,77 • 156x INCC R$ 1.586,95 • Black 36x s/ juros: R$ 3.820,43/mês + 2 anuais R$ 13.753,54 + dez/29 R$ 110.028,35","lat":-22.3968057,"lng":-49.0293375},{"q":"L","l":"15","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":275070.86,"va":247563.78,"e":27507.09,"p":"Módulo I (Fase I) • À vista (-10%): R$ 247.563,78 • Entrada 10%: R$ 27.507,09 • 12x fixas R$ 20.630,31 • 36x INCC R$ 6.876,77 • 156x INCC R$ 1.586,95 • Black 36x s/ juros: R$ 3.820,43/mês + 2 anuais R$ 13.753,54 + dez/29 R$ 110.028,35","lat":-22.3969444,"lng":-49.0291823},{"q":"L","l":"16","t":"LOTE RESIDENCIAL • MÓDULO I","m":330.0,"v":330085.04,"va":297076.54,"e":33008.5,"p":"Módulo I (Fase I) • À vista (-10%): R$ 297.076,54 • Entrada 10%: R$ 33.008,50 • 12x fixas R$ 24.756,38 • 36x INCC R$ 8.252,13 • 156x INCC R$ 1.904,34 • Black 36x s/ juros: R$ 4.584,51/mês + 2 anuais R$ 16.504,25 + dez/29 R$ 132.034,02","lat":-22.3970054,"lng":-49.0290593},{"q":"L","l":"17","t":"LOTE RESIDENCIAL • MÓDULO I","m":442.46,"v":442574.03,"va":398316.62,"e":44257.4,"p":"Módulo I (Fase I) • À vista (-10%): R$ 398.316,62 • Entrada 10%: R$ 44.257,40 • 12x fixas R$ 33.193,05 • 36x INCC R$ 11.064,35 • 156x INCC R$ 2.553,31 • Black 36x s/ juros: R$ 6.146,86/mês + 2 anuais R$ 22.128,70 + dez/29 R$ 177.029,61","lat":-22.3968019,"lng":-49.029039},{"q":"L","l":"18","t":"LOTE RESIDENCIAL • MÓDULO I","m":300.0,"v":300077.31,"va":270069.58,"e":30007.73,"p":"Módulo I (Fase I) • À vista (-10%): R$ 270.069,58 • Entrada 10%: R$ 30.007,73 • 12x fixas R$ 22.505,80 • 36x INCC R$ 7.501,93 • 156x INCC R$ 1.731,22 • Black 36x s/ juros: R$ 4.167,74/mês + 2 anuais R$ 15.003,87 + dez/29 R$ 120.030,92","lat":-22.3967082,"lng":-49.0291529},{"q":"L","l":"19","t":"LOTE RESIDENCIAL • MÓDULO I","m":300.0,"v":300077.31,"va":270069.58,"e":30007.73,"p":"Módulo I (Fase I) • À vista (-10%): R$ 270.069,58 • Entrada 10%: R$ 30.007,73 • 12x fixas R$ 22.505,80 • 36x INCC R$ 7.501,93 • 156x INCC R$ 1.731,22 • Black 36x s/ juros: R$ 4.167,74/mês + 2 anuais R$ 15.003,87 + dez/29 R$ 120.030,92","lat":-22.3966125,"lng":-49.0292272},{"q":"L","l":"20","t":"LOTE RESIDENCIAL • MÓDULO I","m":302.21,"v":302287.9,"va":272059.11,"e":30228.79,"p":"Módulo I (Fase I) • À vista (-10%): R$ 272.059,11 • Entrada 10%: R$ 30.228,79 • 12x fixas R$ 22.671,59 • 36x INCC R$ 7.557,20 • 156x INCC R$ 1.743,97 • Black 36x s/ juros: R$ 4.198,44/mês + 2 anuais R$ 15.114,39 + dez/29 R$ 120.915,16","lat":-22.3965222,"lng":-49.0293054},{"q":"L","l":"21","t":"LOTE RESIDENCIAL • MÓDULO I","m":286.73,"v":286803.89,"va":258123.5,"e":28680.39,"p":"Módulo I (Fase I) • À vista (-10%): R$ 258.123,50 • Entrada 10%: R$ 28.680,39 • 12x fixas R$ 21.510,29 • 36x INCC R$ 7.170,10 • 156x INCC R$ 1.654,64 • Black 36x s/ juros: R$ 3.983,39/mês + 2 anuais R$ 14.340,19 + dez/29 R$ 114.721,56","lat":-22.3964402,"lng":-49.0293771},{"q":"L","l":"23","t":"LOTE RESIDENCIAL • MÓDULO I","m":325.15,"v":297316.74,"va":267585.07,"e":29731.67,"p":"Módulo I (Fase I) • À vista (-10%): R$ 267.585,07 • Entrada 10%: R$ 29.731,67 • 12x fixas R$ 22.298,76 • 36x INCC R$ 7.432,92 • 156x INCC R$ 1.715,29 • Black 36x s/ juros: R$ 4.129,40/mês + 2 anuais R$ 14.865,84 + dez/29 R$ 118.926,70","lat":-22.3962846,"lng":-49.0295083},{"q":"L","l":"24","t":"LOTE RESIDENCIAL • MÓDULO I","m":310.12,"v":283573.3,"va":255215.97,"e":28357.33,"p":"Módulo I (Fase I) • À vista (-10%): R$ 255.215,97 • Entrada 10%: R$ 28.357,33 • 12x fixas R$ 21.268,00 • 36x INCC R$ 7.089,33 • 156x INCC R$ 1.636,00 • Black 36x s/ juros: R$ 3.938,52/mês + 2 anuais R$ 14.178,67 + dez/29 R$ 113.429,32","lat":-22.3962212,"lng":-49.0295869},{"q":"L","l":"25","t":"LOTE RESIDENCIAL • MÓDULO I","m":296.92,"v":271503.25,"va":244352.92,"e":27150.32,"p":"Módulo I (Fase I) • À vista (-10%): R$ 244.352,92 • Entrada 10%: R$ 27.150,32 • 12x fixas R$ 20.362,74 • 36x INCC R$ 6.787,58 • 156x INCC R$ 1.566,36 • Black 36x s/ juros: R$ 3.770,88/mês + 2 anuais R$ 13.575,16 + dez/29 R$ 108.601,30","lat":-22.3961562,"lng":-49.0296788},{"q":"L","l":"26","t":"LOTE RESIDENCIAL • MÓDULO I","m":307.95,"v":281589.08,"va":253430.17,"e":28158.91,"p":"Módulo I (Fase I) • À vista (-10%): R$ 253.430,17 • Entrada 10%: R$ 28.158,91 • 12x fixas R$ 21.119,18 • 36x INCC R$ 7.039,73 • 156x INCC R$ 1.624,55 • Black 36x s/ juros: R$ 3.910,96/mês + 2 anuais R$ 14.079,45 + dez/29 R$ 112.635,63","lat":-22.3960771,"lng":-49.0297538},{"q":"M","l":"01","t":"LOTE RESIDENCIAL • MÓDULO I","m":280.85,"v":216057.05,"va":194451.34,"e":21605.7,"p":"Módulo I (Fase I) • À vista (-10%): R$ 194.451,34 • Entrada 10%: R$ 21.605,70 • 12x fixas R$ 16.204,28 • 36x INCC R$ 5.401,43 • 156x INCC R$ 1.246,48 • Black 36x s/ juros: R$ 3.000,79/mês + 2 anuais R$ 10.802,85 + dez/29 R$ 86.422,82","lat":-22.4000217,"lng":-49.0326398},{"q":"M","l":"02","t":"LOTE RESIDENCIAL • MÓDULO I","m":278.9,"v":214556.92,"va":193101.23,"e":21455.69,"p":"Módulo I (Fase I) • À vista (-10%): R$ 193.101,23 • Entrada 10%: R$ 21.455,69 • 12x fixas R$ 16.091,77 • 36x INCC R$ 5.363,92 • 156x INCC R$ 1.237,83 • Black 36x s/ juros: R$ 2.979,96/mês + 2 anuais R$ 10.727,85 + dez/29 R$ 85.822,77","lat":-22.3999597,"lng":-49.0325325},{"q":"M","l":"03","t":"LOTE RESIDENCIAL • MÓDULO I","m":278.78,"v":214464.59,"va":193018.13,"e":21446.46,"p":"Módulo I (Fase I) • À vista (-10%): R$ 193.018,13 • Entrada 10%: R$ 21.446,46 • 12x fixas R$ 16.084,84 • 36x INCC R$ 5.361,61 • 156x INCC R$ 1.237,30 • Black 36x s/ juros: R$ 2.978,67/mês + 2 anuais R$ 10.723,23 + dez/29 R$ 85.785,84","lat":-22.3999072,"lng":-49.0324425},{"q":"M","l":"04","t":"LOTE RESIDENCIAL • MÓDULO I","m":278.66,"v":214372.29,"va":192935.06,"e":21437.23,"p":"Módulo I (Fase I) • À vista (-10%): R$ 192.935,06 • Entrada 10%: R$ 21.437,23 • 12x fixas R$ 16.077,92 • 36x INCC R$ 5.359,31 • 156x INCC R$ 1.236,76 • Black 36x s/ juros: R$ 2.977,39/mês + 2 anuais R$ 10.718,61 + dez/29 R$ 85.748,92","lat":-22.3998546,"lng":-49.0323526},{"q":"M","l":"05","t":"LOTE RESIDENCIAL • MÓDULO I","m":278.55,"v":214287.64,"va":192858.88,"e":21428.76,"p":"Módulo I (Fase I) • À vista (-10%): R$ 192.858,88 • Entrada 10%: R$ 21.428,76 • 12x fixas R$ 16.071,57 • 36x INCC R$ 5.357,19 • 156x INCC R$ 1.236,27 • Black 36x s/ juros: R$ 2.976,22/mês + 2 anuais R$ 10.714,38 + dez/29 R$ 85.715,06","lat":-22.3998033,"lng":-49.0322648},{"q":"M","l":"06","t":"LOTE RESIDENCIAL • MÓDULO I","m":278.43,"v":214195.35,"va":192775.82,"e":21419.54,"p":"Módulo I (Fase I) • À vista (-10%): R$ 192.775,82 • Entrada 10%: R$ 21.419,54 • 12x fixas R$ 16.064,65 • 36x INCC R$ 5.354,88 • 156x INCC R$ 1.235,74 • Black 36x s/ juros: R$ 2.974,94/mês + 2 anuais R$ 10.709,77 + dez/29 R$ 85.678,14","lat":-22.3997522,"lng":-49.0321773},{"q":"M","l":"09","t":"LOTE RESIDENCIAL • MÓDULO I","m":278.07,"v":213918.39,"va":192526.55,"e":21391.84,"p":"Módulo I (Fase I) • À vista (-10%): R$ 192.526,55 • Entrada 10%: R$ 21.391,84 • 12x fixas R$ 16.043,88 • 36x INCC R$ 5.347,96 • 156x INCC R$ 1.234,14 • Black 36x s/ juros: R$ 2.971,09/mês + 2 anuais R$ 10.695,92 + dez/29 R$ 85.567,35","lat":-22.3995959,"lng":-49.0319096},{"q":"M","l":"11","t":"LOTE RESIDENCIAL • MÓDULO I","m":277.84,"v":213741.45,"va":192367.31,"e":21374.15,"p":"Módulo I (Fase I) • À vista (-10%): R$ 192.367,31 • Entrada 10%: R$ 21.374,15 • 12x fixas R$ 16.030,61 • 36x INCC R$ 5.343,54 • 156x INCC R$ 1.233,12 • Black 36x s/ juros: R$ 2.968,63/mês + 2 anuais R$ 10.687,07 + dez/29 R$ 85.496,58","lat":-22.3994922,"lng":-49.0317322},{"q":"M","l":"13","t":"LOTE RESIDENCIAL • MÓDULO I","m":277.6,"v":213556.82,"va":192201.14,"e":21355.68,"p":"Módulo I (Fase I) • À vista (-10%): R$ 192.201,14 • Entrada 10%: R$ 21.355,68 • 12x fixas R$ 16.016,76 • 36x INCC R$ 5.338,92 • 156x INCC R$ 1.232,06 • Black 36x s/ juros: R$ 2.966,07/mês + 2 anuais R$ 10.677,84 + dez/29 R$ 85.422,73","lat":-22.3993872,"lng":-49.0315523},{"q":"M","l":"14","t":"LOTE RESIDENCIAL • MÓDULO I","m":277.49,"v":213472.2,"va":192124.98,"e":21347.22,"p":"Módulo I (Fase I) • À vista (-10%): R$ 192.124,98 • Entrada 10%: R$ 21.347,22 • 12x fixas R$ 16.010,41 • 36x INCC R$ 5.336,80 • 156x INCC R$ 1.231,57 • Black 36x s/ juros: R$ 2.964,89/mês + 2 anuais R$ 10.673,61 + dez/29 R$ 85.388,88","lat":-22.3993359,"lng":-49.0314646},{"q":"N","l":"11","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.93,"v":231224.98,"va":208102.48,"e":23122.5,"p":"Módulo I (Fase I) • À vista (-10%): R$ 208.102,48 • Entrada 10%: R$ 23.122,50 • 12x fixas R$ 17.341,87 • 36x INCC R$ 5.780,62 • 156x INCC R$ 1.333,99 • Black 36x s/ juros: R$ 3.211,46/mês + 2 anuais R$ 11.561,25 + dez/29 R$ 92.489,99","lat":-22.3983282,"lng":-49.0297342},{"q":"N","l":"17","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.93,"v":239516.85,"va":215565.16,"e":23951.68,"p":"Módulo I (Fase I) • À vista (-10%): R$ 215.565,16 • Entrada 10%: R$ 23.951,68 • 12x fixas R$ 17.963,76 • 36x INCC R$ 5.987,92 • 156x INCC R$ 1.381,83 • Black 36x s/ juros: R$ 3.326,62/mês + 2 anuais R$ 11.975,84 + dez/29 R$ 95.806,74","lat":-22.3980156,"lng":-49.0291992},{"q":"N","l":"18","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.93,"v":252310.02,"va":227079.02,"e":25231.0,"p":"Módulo I (Fase I) • À vista (-10%): R$ 227.079,02 • Entrada 10%: R$ 25.231,00 • 12x fixas R$ 18.923,25 • 36x INCC R$ 6.307,75 • 156x INCC R$ 1.455,63 • Black 36x s/ juros: R$ 3.504,31/mês + 2 anuais R$ 12.615,50 + dez/29 R$ 100.924,01","lat":-22.3979644,"lng":-49.0291114},{"q":"N","l":"19","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.93,"v":276001.12,"va":248401.01,"e":27600.11,"p":"Módulo I (Fase I) • À vista (-10%): R$ 248.401,01 • Entrada 10%: R$ 27.600,11 • 12x fixas R$ 20.700,08 • 36x INCC R$ 6.900,03 • 156x INCC R$ 1.592,31 • Black 36x s/ juros: R$ 3.833,35/mês + 2 anuais R$ 13.800,06 + dez/29 R$ 110.400,45","lat":-22.3979132,"lng":-49.0290239},{"q":"N","l":"20","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.93,"v":276001.12,"va":248401.01,"e":27600.11,"p":"Módulo I (Fase I) • À vista (-10%): R$ 248.401,01 • Entrada 10%: R$ 27.600,11 • 12x fixas R$ 20.700,08 • 36x INCC R$ 6.900,03 • 156x INCC R$ 1.592,31 • Black 36x s/ juros: R$ 3.833,35/mês + 2 anuais R$ 13.800,06 + dez/29 R$ 110.400,45","lat":-22.3978607,"lng":-49.028934},{"q":"N","l":"21","t":"LOTE RESIDENCIAL • MÓDULO I","m":276.53,"v":276601.26,"va":248941.13,"e":27660.13,"p":"Módulo I (Fase I) • À vista (-10%): R$ 248.941,13 • Entrada 10%: R$ 27.660,13 • 12x fixas R$ 20.745,09 • 36x INCC R$ 6.915,03 • 156x INCC R$ 1.595,78 • Black 36x s/ juros: R$ 3.841,68/mês + 2 anuais R$ 13.830,06 + dez/29 R$ 110.640,50","lat":-22.3978073,"lng":-49.0288443},{"q":"N","l":"22","t":"LOTE RESIDENCIAL • MÓDULO I","m":307.48,"v":307559.23,"va":276803.31,"e":30755.92,"p":"Módulo I (Fase I) • À vista (-10%): R$ 276.803,31 • Entrada 10%: R$ 30.755,92 • 12x fixas R$ 23.066,94 • 36x INCC R$ 7.688,98 • 156x INCC R$ 1.774,38 • Black 36x s/ juros: R$ 4.271,66/mês + 2 anuais R$ 15.377,96 + dez/29 R$ 123.023,69","lat":-22.3977464,"lng":-49.0287708},{"q":"O","l":"01","t":"LOTE RESIDENCIAL • MÓDULO I","m":332.74,"v":304257.02,"va":273831.31,"e":30425.7,"p":"Módulo I (Fase I) • À vista (-10%): R$ 273.831,31 • Entrada 10%: R$ 30.425,70 • 12x fixas R$ 22.819,28 • 36x INCC R$ 7.606,43 • 156x INCC R$ 1.755,33 • Black 36x s/ juros: R$ 4.225,79/mês + 2 anuais R$ 15.212,85 + dez/29 R$ 121.702,81","lat":-22.3957591,"lng":-49.0292165},{"q":"O","l":"02","t":"LOTE RESIDENCIAL • MÓDULO I","m":317.91,"v":290696.49,"va":261626.84,"e":29069.65,"p":"Módulo I (Fase I) • À vista (-10%): R$ 261.626,84 • Entrada 10%: R$ 29.069,65 • 12x fixas R$ 21.802,24 • 36x INCC R$ 7.267,41 • 156x INCC R$ 1.677,10 • Black 36x s/ juros: R$ 4.037,45/mês + 2 anuais R$ 14.534,82 + dez/29 R$ 116.278,60","lat":-22.3958399,"lng":-49.0291742},{"q":"O","l":"03","t":"LOTE RESIDENCIAL • MÓDULO I","m":355.77,"v":325315.62,"va":292784.06,"e":32531.56,"p":"Módulo I (Fase I) • À vista (-10%): R$ 292.784,06 • Entrada 10%: R$ 32.531,56 • 12x fixas R$ 24.398,67 • 36x INCC R$ 8.132,89 • 156x INCC R$ 1.876,82 • Black 36x s/ juros: R$ 4.518,27/mês + 2 anuais R$ 16.265,78 + dez/29 R$ 130.126,25","lat":-22.3959345,"lng":-49.029143},{"q":"O","l":"04","t":"LOTE RESIDENCIAL • MÓDULO I","m":375.13,"v":343018.38,"va":308716.54,"e":34301.84,"p":"Módulo I (Fase I) • À vista (-10%): R$ 308.716,54 • Entrada 10%: R$ 34.301,84 • 12x fixas R$ 25.726,38 • 36x INCC R$ 8.575,46 • 156x INCC R$ 1.978,95 • Black 36x s/ juros: R$ 4.764,14/mês + 2 anuais R$ 17.150,92 + dez/29 R$ 137.207,35","lat":-22.3960285,"lng":-49.0291167},{"q":"O","l":"05","t":"LOTE RESIDENCIAL • MÓDULO I","m":352.0,"v":321868.34,"va":289681.5,"e":32186.83,"p":"Módulo I (Fase I) • À vista (-10%): R$ 289.681,50 • Entrada 10%: R$ 32.186,83 • 12x fixas R$ 24.140,13 • 36x INCC R$ 8.046,71 • 156x INCC R$ 1.856,93 • Black 36x s/ juros: R$ 4.470,39/mês + 2 anuais R$ 16.093,42 + dez/29 R$ 128.747,34","lat":-22.3961151,"lng":-49.0290683},{"q":"O","l":"06","t":"LOTE RESIDENCIAL • MÓDULO I","m":327.35,"v":327434.37,"va":294690.93,"e":32743.44,"p":"Módulo I (Fase I) • À vista (-10%): R$ 294.690,93 • Entrada 10%: R$ 32.743,44 • 12x fixas R$ 24.557,58 • 36x INCC R$ 8.185,86 • 156x INCC R$ 1.889,04 • Black 36x s/ juros: R$ 4.547,70/mês + 2 anuais R$ 16.371,72 + dez/29 R$ 130.973,75","lat":-22.3962005,"lng":-49.0290166},{"q":"O","l":"07","t":"LOTE RESIDENCIAL • MÓDULO I","m":302.7,"v":302778.01,"va":272500.21,"e":30277.8,"p":"Módulo I (Fase I) • À vista (-10%): R$ 272.500,21 • Entrada 10%: R$ 30.277,80 • 12x fixas R$ 22.708,35 • 36x INCC R$ 7.569,45 • 156x INCC R$ 1.746,80 • Black 36x s/ juros: R$ 4.205,25/mês + 2 anuais R$ 15.138,90 + dez/29 R$ 121.111,21","lat":-22.3962871,"lng":-49.028967},{"q":"O","l":"08","t":"LOTE RESIDENCIAL • MÓDULO I","m":278.04,"v":278111.66,"va":250300.49,"e":27811.17,"p":"Módulo I (Fase I) • À vista (-10%): R$ 250.300,49 • Entrada 10%: R$ 27.811,17 • 12x fixas R$ 20.858,37 • 36x INCC R$ 6.952,79 • 156x INCC R$ 1.604,49 • Black 36x s/ juros: R$ 3.862,66/mês + 2 anuais R$ 13.905,58 + dez/29 R$ 111.244,66","lat":-22.3963745,"lng":-49.0289169},{"q":"O","l":"09","t":"LOTE RESIDENCIAL • MÓDULO I","m":286.03,"v":286103.71,"va":257493.34,"e":28610.37,"p":"Módulo I (Fase I) • À vista (-10%): R$ 257.493,34 • Entrada 10%: R$ 28.610,37 • 12x fixas R$ 21.457,78 • 36x INCC R$ 7.152,59 • 156x INCC R$ 1.650,60 • Black 36x s/ juros: R$ 3.973,66/mês + 2 anuais R$ 14.305,19 + dez/29 R$ 114.441,49","lat":-22.3964666,"lng":-49.0288625},{"q":"O","l":"10","t":"LOTE RESIDENCIAL • MÓDULO I","m":275.0,"v":275070.86,"va":247563.78,"e":27507.09,"p":"Módulo I (Fase I) • À vista (-10%): R$ 247.563,78 • Entrada 10%: R$ 27.507,09 • 12x fixas R$ 20.630,31 • 36x INCC R$ 6.876,77 • 156x INCC R$ 1.586,95 • Black 36x s/ juros: R$ 3.820,43/mês + 2 anuais R$ 13.753,54 + dez/29 R$ 110.028,35","lat":-22.3965499,"lng":-49.0287965},{"q":"O","l":"11","t":"LOTE RESIDENCIAL • MÓDULO I","m":350.94,"v":351030.44,"va":315927.39,"e":35103.04,"p":"Módulo I (Fase I) • À vista (-10%): R$ 315.927,39 • Entrada 10%: R$ 35.103,04 • 12x fixas R$ 26.327,28 • 36x INCC R$ 8.775,76 • 156x INCC R$ 2.025,18 • Black 36x s/ juros: R$ 4.875,42/mês + 2 anuais R$ 17.551,52 + dez/29 R$ 140.412,17","lat":-22.396698,"lng":-49.0287326}]
DEFAULT_LAUNCH_LOTS['newvalley'] = [{"q":"TA-17A","l":"1701","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":17,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":768159,"va":768159,"e":61453,"p":"Entrada 8% (R$ 61.453) + 47x R$ 4.249 + 3 anuais R$ 15.363 + Financiamento ago/30 (R$ 460.895)"},{"q":"TA-17A","l":"1702","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":17,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":768159,"va":768159,"e":61453,"p":"Entrada 8% (R$ 61.453) + 47x R$ 4.249 + 3 anuais R$ 15.363 + Financiamento ago/30 (R$ 460.895)"},{"q":"TA-16A","l":"1601","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":16,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":768159,"va":768159,"e":61453,"p":"Entrada 8% (R$ 61.453) + 47x R$ 4.249 + 3 anuais R$ 15.363 + Financiamento ago/30 (R$ 460.895)"},{"q":"TA-16A","l":"1602","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":16,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":768159,"va":768159,"e":61453,"p":"Entrada 8% (R$ 61.453) + 47x R$ 4.249 + 3 anuais R$ 15.363 + Financiamento ago/30 (R$ 460.895)"},{"q":"TA-15A","l":"1501","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":15,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":768159,"va":768159,"e":61453,"p":"Entrada 8% (R$ 61.453) + 47x R$ 4.249 + 3 anuais R$ 15.363 + Financiamento ago/30 (R$ 460.895)"},{"q":"TA-14A","l":"1402","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":14,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":768159,"va":768159,"e":61453,"p":"Entrada 8% (R$ 61.453) + 47x R$ 4.249 + 3 anuais R$ 15.363 + Financiamento ago/30 (R$ 460.895)"},{"q":"TA-14A","l":"1406","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":14,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":804355,"va":804355,"e":64348,"p":"Entrada 8% (R$ 64.348) + 47x R$ 4.450 + 3 anuais R$ 16.087 + Financiamento ago/30 (R$ 482.613)"},{"q":"TA-14A","l":"1407","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":14,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":804355,"va":804355,"e":64348,"p":"Entrada 8% (R$ 64.348) + 47x R$ 4.450 + 3 anuais R$ 16.087 + Financiamento ago/30 (R$ 482.613)"},{"q":"TA-13A","l":"1301","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":13,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":707832,"va":707832,"e":62418,"p":"Entrada 8% (R$ 62.418) + 47x R$ 4.316 + 3 anuais R$ 15.604 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-13A","l":"1307","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":13,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":756094,"va":756094,"e":64348,"p":"Entrada 8% (R$ 64.348) + 47x R$ 4.450 + 3 anuais R$ 16.087 + Financiamento ago/30 (R$ 434.352)"},{"q":"TA-12A","l":"1201","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":12,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":707832,"va":707832,"e":62418,"p":"Entrada 8% (R$ 62.418) + 47x R$ 4.316 + 3 anuais R$ 15.604 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-12A","l":"1202","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":12,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":707832,"va":707832,"e":62418,"p":"Entrada 8% (R$ 62.418) + 47x R$ 4.316 + 3 anuais R$ 15.604 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-12A","l":"1207","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":12,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":756094,"va":756094,"e":64348,"p":"Entrada 8% (R$ 64.348) + 47x R$ 4.450 + 3 anuais R$ 16.087 + Financiamento ago/30 (R$ 434.352)"},{"q":"TA-11A","l":"1101","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":11,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":707832,"va":707832,"e":62418,"p":"Entrada 8% (R$ 62.418) + 47x R$ 4.316 + 3 anuais R$ 15.604 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-10A","l":"1002","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":10,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":659571,"va":659571,"e":52766,"p":"Entrada 8% (R$ 52.766) + 47x R$ 3.649 + 3 anuais R$ 13.191 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-9A","l":"901","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":9,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":659571,"va":659571,"e":52766,"p":"Entrada 8% (R$ 52.766) + 47x R$ 3.649 + 3 anuais R$ 13.191 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-9A","l":"902","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":9,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":659571,"va":659571,"e":52766,"p":"Entrada 8% (R$ 52.766) + 47x R$ 3.649 + 3 anuais R$ 13.191 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-9A","l":"906","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":9,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":723919,"va":723919,"e":57914,"p":"Entrada 8% (R$ 57.914) + 47x R$ 4.005 + 3 anuais R$ 14.478 + Financiamento ago/30 (R$ 434.352)"},{"q":"TA-8A","l":"801","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":8,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":659571,"va":659571,"e":52766,"p":"Entrada 8% (R$ 52.766) + 47x R$ 3.649 + 3 anuais R$ 13.191 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-8A","l":"802","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":8,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":659571,"va":659571,"e":52766,"p":"Entrada 8% (R$ 52.766) + 47x R$ 3.649 + 3 anuais R$ 13.191 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-8A","l":"806","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":8,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":723919,"va":723919,"e":57914,"p":"Entrada 8% (R$ 57.914) + 47x R$ 4.005 + 3 anuais R$ 14.478 + Financiamento ago/30 (R$ 434.352)"},{"q":"TA-8A","l":"807","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":8,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":723919,"va":723919,"e":57914,"p":"Entrada 8% (R$ 57.914) + 47x R$ 4.005 + 3 anuais R$ 14.478 + Financiamento ago/30 (R$ 434.352)"},{"q":"TA-6A","l":"602","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":6,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":643484,"va":643484,"e":51479,"p":"Entrada 8% (R$ 51.479) + 47x R$ 3.560 + 3 anuais R$ 12.870 + Financiamento ago/30 (R$ 386.090)"},{"q":"TA-6A","l":"607","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":6,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":706545,"va":706545,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.916 + 3 anuais R$ 14.157 + Financiamento ago/30 (R$ 424.699)"},{"q":"TA-5A","l":"502","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":5,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":643484,"va":643484,"e":51479,"p":"Entrada 8% (R$ 51.479) + 47x R$ 3.560 + 3 anuais R$ 12.870 + Financiamento ago/30 (R$ 386.090)"},{"q":"TA-5A","l":"506","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":5,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":706545,"va":706545,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.916 + 3 anuais R$ 14.157 + Financiamento ago/30 (R$ 424.699)"},{"q":"TA-4A","l":"407","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":4,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":691745,"va":691745,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.827 + 3 anuais R$ 13.835 + Financiamento ago/30 (R$ 415.047)"},{"q":"TA-3A","l":"301","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":3,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":627397,"va":627397,"e":50192,"p":"Entrada 8% (R$ 50.192) + 47x R$ 3.471 + 3 anuais R$ 12.548 + Financiamento ago/30 (R$ 376.438)"},{"q":"TA-3A","l":"306","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":3,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":691745,"va":691745,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.827 + 3 anuais R$ 13.835 + Financiamento ago/30 (R$ 415.047)"},{"q":"TA-3A","l":"307","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":3,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":691745,"va":691745,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.827 + 3 anuais R$ 13.835 + Financiamento ago/30 (R$ 415.047)"},{"q":"TA-2A","l":"201","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":2,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":627397,"va":627397,"e":50192,"p":"Entrada 8% (R$ 50.192) + 47x R$ 3.471 + 3 anuais R$ 12.548 + Financiamento ago/30 (R$ 376.438)"},{"q":"TA-2A","l":"202","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":2,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":627397,"va":627397,"e":50192,"p":"Entrada 8% (R$ 50.192) + 47x R$ 3.471 + 3 anuais R$ 12.548 + Financiamento ago/30 (R$ 376.438)"},{"q":"TA-2A","l":"206","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":2,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":691745,"va":691745,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.827 + 3 anuais R$ 13.835 + Financiamento ago/30 (R$ 415.047)"},{"q":"TA-2A","l":"207","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":2,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":691745,"va":691745,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.827 + 3 anuais R$ 13.835 + Financiamento ago/30 (R$ 415.047)"},{"q":"TA-17A","l":"1710","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":17,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-16A","l":"1608","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":16,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-16A","l":"1609","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":16,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-16A","l":"1610","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":16,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-15A","l":"1509","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":15,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-15A","l":"1510","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":15,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-14A","l":"1409","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":14,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-13A","l":"1309","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":13,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-13A","l":"1310","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":13,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-12A","l":"1209","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":12,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-12A","l":"1210","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":12,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-10A","l":"1009","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":10,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":440625,"va":440625,"e":35250,"p":"Entrada 8% (R$ 35.250) + 47x R$ 2.437 + 3 anuais R$ 8.812 + Financiamento ago/30 (R$ 264.375)"},{"q":"TA-8A","l":"810","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":8,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":440625,"va":440625,"e":35250,"p":"Entrada 8% (R$ 35.250) + 47x R$ 2.437 + 3 anuais R$ 8.812 + Financiamento ago/30 (R$ 264.375)"},{"q":"TA-5A","l":"509","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":5,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":437093,"va":437093,"e":34967,"p":"Entrada 8% (R$ 34.967) + 47x R$ 2.418 + 3 anuais R$ 8.742 + Financiamento ago/30 (R$ 262.256)"},{"q":"TA-4A","l":"408","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":4,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":437093,"va":437093,"e":34967,"p":"Entrada 8% (R$ 34.967) + 47x R$ 2.418 + 3 anuais R$ 8.742 + Financiamento ago/30 (R$ 262.256)"},{"q":"TA-4A","l":"409","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":4,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":437093,"va":437093,"e":34967,"p":"Entrada 8% (R$ 34.967) + 47x R$ 2.418 + 3 anuais R$ 8.742 + Financiamento ago/30 (R$ 262.256)"},{"q":"TA-3A","l":"309","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":3,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":437093,"va":437093,"e":34967,"p":"Entrada 8% (R$ 34.967) + 47x R$ 2.418 + 3 anuais R$ 8.742 + Financiamento ago/30 (R$ 262.256)"},{"q":"TA-3A","l":"310","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":3,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":437093,"va":437093,"e":34967,"p":"Entrada 8% (R$ 34.967) + 47x R$ 2.418 + 3 anuais R$ 8.742 + Financiamento ago/30 (R$ 262.256)"},{"q":"TA-2A","l":"210","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":2,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":437093,"va":437093,"e":34967,"p":"Entrada 8% (R$ 34.967) + 47x R$ 2.418 + 3 anuais R$ 8.742 + Financiamento ago/30 (R$ 262.256)"},{"q":"TA-13A","l":"1305","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":13,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":788054,"va":788054,"e":63044,"p":"Entrada 8% (R$ 63.044) + 47x R$ 4.359 + 3 anuais R$ 15.761 + Financiamento ago/30 (R$ 472.832)"},{"q":"TA-13A","l":"1308","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":13,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":788054,"va":788054,"e":63044,"p":"Entrada 8% (R$ 63.044) + 47x R$ 4.359 + 3 anuais R$ 15.761 + Financiamento ago/30 (R$ 472.832)"},{"q":"TA-11A","l":"1105","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":11,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":743054,"va":743054,"e":59444,"p":"Entrada 8% (R$ 59.444) + 47x R$ 4.111 + 3 anuais R$ 14.861 + Financiamento ago/30 (R$ 445.832)"},{"q":"TA-9A","l":"905","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":9,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":743054,"va":743054,"e":59444,"p":"Entrada 8% (R$ 59.444) + 47x R$ 4.111 + 3 anuais R$ 14.861 + Financiamento ago/30 (R$ 445.832)"},{"q":"TA-9A","l":"908","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":9,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":743054,"va":743054,"e":59444,"p":"Entrada 8% (R$ 59.444) + 47x R$ 4.111 + 3 anuais R$ 14.861 + Financiamento ago/30 (R$ 445.832)"},{"q":"TA-7A","l":"708","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":7,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":690249,"va":690249,"e":55220,"p":"Entrada 8% (R$ 55.220) + 47x R$ 3.818 + 3 anuais R$ 13.805 + Financiamento ago/30 (R$ 414.150)"},{"q":"TA-5A","l":"508","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":5,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":690249,"va":690249,"e":55220,"p":"Entrada 8% (R$ 55.220) + 47x R$ 3.818 + 3 anuais R$ 13.805 + Financiamento ago/30 (R$ 414.150)"},{"q":"TB-8A","l":"S807","m":36.63,"t":"Sala Comercial (8º Andar)","prod":"sala","torre":"Torre B Office","andar":8,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":489264,"va":489264,"e":39141,"p":"Entrada 8% (R$ 39.141) + 47x R$ 2.707 + 3 anuais R$ 9.785 + Financiamento ago/30 (R$ 293.558)"},{"q":"TB-8A","l":"S808","m":36.63,"t":"Sala Comercial (8º Andar)","prod":"sala","torre":"Torre B Office","andar":8,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":489264,"va":489264,"e":39141,"p":"Entrada 8% (R$ 39.141) + 47x R$ 2.707 + 3 anuais R$ 9.785 + Financiamento ago/30 (R$ 293.558)"},{"q":"TB-8A","l":"S809","m":36.63,"t":"Sala Comercial (8º Andar)","prod":"sala","torre":"Torre B Office","andar":8,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":489264,"va":489264,"e":39141,"p":"Entrada 8% (R$ 39.141) + 47x R$ 2.707 + 3 anuais R$ 9.785 + Financiamento ago/30 (R$ 293.558)"},{"q":"TB-8A","l":"S810","m":36.63,"t":"Sala Comercial (8º Andar)","prod":"sala","torre":"Torre B Office","andar":8,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":489264,"va":489264,"e":39141,"p":"Entrada 8% (R$ 39.141) + 47x R$ 2.707 + 3 anuais R$ 9.785 + Financiamento ago/30 (R$ 293.558)"},{"q":"TB-6A","l":"S610","m":36.63,"t":"Sala Comercial (6º Andar)","prod":"sala","torre":"Torre B Office","andar":6,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":489264,"va":489264,"e":39141,"p":"Entrada 8% (R$ 39.141) + 47x R$ 2.707 + 3 anuais R$ 9.785 + Financiamento ago/30 (R$ 293.558)"},{"q":"TB-6A","l":"S611","m":38.09,"t":"Sala Comercial (6º Andar)","prod":"sala","torre":"Torre B Office","andar":6,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":503462,"va":503462,"e":40277,"p":"Entrada 8% (R$ 40.277) + 47x R$ 2.785 + 3 anuais R$ 10.069 + Financiamento ago/30 (R$ 302.077)"},{"q":"TB-4A","l":"S409","m":36.63,"t":"Sala Comercial (4º Andar)","prod":"sala","torre":"Torre B Office","andar":4,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":479064,"va":479064,"e":38325,"p":"Entrada 8% (R$ 38.325) + 47x R$ 2.650 + 3 anuais R$ 9.581 + Financiamento ago/30 (R$ 287.439)"},{"q":"TB-4A","l":"S410","m":36.63,"t":"Sala Comercial (4º Andar)","prod":"sala","torre":"Torre B Office","andar":4,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":479064,"va":479064,"e":38325,"p":"Entrada 8% (R$ 38.325) + 47x R$ 2.650 + 3 anuais R$ 9.581 + Financiamento ago/30 (R$ 287.439)"},{"q":"TB-4A","l":"S411","m":38.09,"t":"Sala Comercial (4º Andar)","prod":"sala","torre":"Torre B Office","andar":4,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":492856,"va":492856,"e":39428,"p":"Entrada 8% (R$ 39.428) + 47x R$ 2.726 + 3 anuais R$ 9.857 + Financiamento ago/30 (R$ 295.713)"},{"q":"TB-3A","l":"S311","m":38.09,"t":"Sala Comercial (3º Andar)","prod":"sala","torre":"Torre B Office","andar":3,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":482250,"va":482250,"e":38580,"p":"Entrada 8% (R$ 38.580) + 47x R$ 2.668 + 3 anuais R$ 9.645 + Financiamento ago/30 (R$ 289.350)"},{"q":"TB-2A","l":"S208","m":36.63,"t":"Sala Comercial (2º Andar)","prod":"sala","torre":"Torre B Office","andar":2,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":468865,"va":468865,"e":37509,"p":"Entrada 8% (R$ 37.509) + 47x R$ 2.594 + 3 anuais R$ 9.377 + Financiamento ago/30 (R$ 281.319)"},{"q":"TB-2A","l":"S209","m":36.63,"t":"Sala Comercial (2º Andar)","prod":"sala","torre":"Torre B Office","andar":2,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":468865,"va":468865,"e":37509,"p":"Entrada 8% (R$ 37.509) + 47x R$ 2.594 + 3 anuais R$ 9.377 + Financiamento ago/30 (R$ 281.319)"},{"q":"TB-2A","l":"S210","m":36.63,"t":"Sala Comercial (2º Andar)","prod":"sala","torre":"Torre B Office","andar":2,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":468865,"va":468865,"e":37509,"p":"Entrada 8% (R$ 37.509) + 47x R$ 2.594 + 3 anuais R$ 9.377 + Financiamento ago/30 (R$ 281.319)"},{"q":"TB-2A","l":"S211","m":38.09,"t":"Sala Comercial (2º Andar)","prod":"sala","torre":"Torre B Office","andar":2,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":482250,"va":482250,"e":38580,"p":"Entrada 8% (R$ 38.580) + 47x R$ 2.668 + 3 anuais R$ 9.645 + Financiamento ago/30 (R$ 289.350)"},{"q":"MALL","l":"L07","m":82.88,"t":"Loja Comercial Térreo","prod":"loja","torre":"Mall Térreo","andar":0,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":1299328,"va":1299328,"e":103946,"p":"Entrada 8% (R$ 103.946) + 47x R$ 7.188 + 3 anuais R$ 25.987 + Financiamento ago/30 (R$ 779.597)"},{"q":"MALL","l":"L08","m":126.99,"t":"Loja Comercial Térreo","prod":"loja","torre":"Mall Térreo","andar":0,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":1990850,"va":1990850,"e":159268,"p":"Entrada 8% (R$ 159.268) + 47x R$ 11.013 + 3 anuais R$ 39.817 + Financiamento ago/30 (R$ 1.194.510)"},{"q":"MALL","l":"L10","m":102.31,"t":"Loja Comercial Térreo","prod":"loja","torre":"Mall Térreo","andar":0,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":1424489,"va":1424489,"e":113959,"p":"Entrada 8% (R$ 113.959) + 47x R$ 7.880 + 3 anuais R$ 28.490 + Financiamento ago/30 (R$ 854.693)"},{"q":"MALL","l":"L11","m":72.31,"t":"Loja Comercial Térreo","prod":"loja","torre":"Mall Térreo","andar":0,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":1006791,"va":1006791,"e":80543,"p":"Entrada 8% (R$ 80.543) + 47x R$ 5.569 + 3 anuais R$ 20.136 + Financiamento ago/30 (R$ 604.075)"},{"q":"MALL","l":"L12","m":185.91,"t":"Loja Comercial Térreo","prod":"loja","torre":"Mall Térreo","andar":0,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":2588474,"va":2588474,"e":207078,"p":"Entrada 8% (R$ 207.078) + 47x R$ 14.319 + 3 anuais R$ 51.769 + Financiamento ago/30 (R$ 1.553.084)"},{"q":"MALL","l":"L13","m":110.3,"t":"Loja Comercial Térreo","prod":"loja","torre":"Mall Térreo","andar":0,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":1535736,"va":1535736,"e":122859,"p":"Entrada 8% (R$ 122.859) + 47x R$ 8.496 + 3 anuais R$ 30.715 + Financiamento ago/30 (R$ 921.441)"}]


def load_launch_lots_from_index_html():
    """Auto-Sync V4.0: lê LANCAMENTOS_LOTES_DB direto do index.html local para nunca perder nenhum lançamento!"""
    out = {}
    if not os.path.exists("index.html"):
        return out
    try:
        txt = open("index.html", "r", encoding="utf-8").read()
        for m in re.finditer(r"LANCAMENTOS_LOTES_DB\.([a-z0-9_]+)\s*=\s*(\[[\s\S]*?\]);", txt):
            k = m.group(1)
            try:
                arr = json.loads(m.group(2))
                if isinstance(arr, list) and arr:
                    out[k] = arr
            except Exception:
                pass
    except Exception:
        pass
    return out

CONDO_META = {
    "harmonis": {
        "nome": "Harmonis Parque Residencial", "cidade": "Bauru - SP", "categoria": "LOTEAMENTO_FECHADO",
        "lp": "/harmonis-bauru.html", "mapa3d": "https://harmonis.guildimob.com/",
        "regiao": "Zona Sul / Eixo de Expansão Bauru",
        "desc": "Condomínio fechado de altíssimo padrão com +244 mil m² de Parque Urbano, 5 Clubes Completos (Golfe, Lagos, Reserve, Social e Sports) e rede elétrica subterrânea.",
        "lazer": ["5 Clubes Exclusivos", "Clube de Golfe", "Clube dos Lagos", "Parque Urbano 244 mil m²", "Rede Subterrânea", "Portaria 24h"],
        "pois": [("Portaria Principal", -22.3695, -49.0410), ("Clube Social & Piscinas", -22.3712, -49.0388), ("Parque Urbano & Lagos", -22.3730, -49.0425)]
    },
    "guestier3": {
        "nome": "Guestier Residencial Boutique III", "cidade": "Piratininga - SP", "categoria": "CONDOMINIO_FECHADO",
        "lp": "/guestier-3-bauru.html", "mapa3d": "https://guildimob.com/guestier-3-bauru.html",
        "regiao": "Destino Guestier — 7 min da Av. Getúlio Vargas",
        "desc": "Condomínio boutique fechado integrado ao Resort Guestier Club 5 estrelas com praia privativa, piscina borda infinita de 50m, Buddha Spa e segurança 24h.",
        "lazer": ["Resort Guestier Club", "Praia Privativa", "Piscina Borda Infinita 50m", "Buddha Spa", "Beach Tennis", "Cinema ao Ar Livre"],
        "pois": [("Portaria Guestier III", -22.4041, -49.1245), ("Resort Guestier Club", -22.4018, -49.1220), ("Praia & Lago", -22.4025, -49.1235)]
    },
    "guestierduplex": {
        "nome": "Guestier Casas Duplex", "cidade": "Piratininga - SP", "categoria": "CONDOMINIO_CASAS",
        "lp": "/guestier-duplex-bauru.html", "mapa3d": "/guestier-duplex-bauru.html#mapa",
        "regiao": "Destino Guestier — 7 min da Av. Getúlio Vargas",
        "desc": "Condomínio fechado de 72 casas duplex (126, 160, 180 e 200 m², 3 ou 4 suítes, 2 vagas cobertas) com lazer interno privativo e acesso ilimitado ao Resort Guestier Club já pronto.",
        "lazer": ["Resort Guestier Club Pronto", "Piscina Privativa do Condomínio", "Academia", "Beach Tennis", "Salão Gourmet", "Portaria 24h"],
        "pois": [("Portaria Casas Duplex", -22.4032, -49.1218), ("Resort Guestier Club", -22.4018, -49.1220), ("Praça Central", -22.4029, -49.1211)]
    },
    "terracota": {
        "nome": "Terracota Ecoliving Residence", "cidade": "Bauru / Agudos - SP", "categoria": "CONDOMINIO_FECHADO",
        "lp": "/terracota-bauru.html", "mapa3d": "/terracota-3d.html",
        "regiao": "Zona Sul — Rod. Marechal Rondon Km 333 (3 min do Alameda)",
        "desc": "Condomínio fechado de lotes de 275 a 500 m² realizado por Almus, 283 Capital e OW Empreendimentos, com 15 itens de lazer, piscinas climatizadas, Market 24h, Food Truck e 135 mil m² de área verde.",
        "lazer": ["Piscinas Climatizadas", "Market Autônomo 24h", "Espaço Food Truck", "Quadra de Tênis Oficial", "Beach Tennis", "Academia Panorâmica", "Pet Place", "Pista de Cooper 3 km"],
        "pois": [("Portaria Principal", -22.39566, -49.02966), ("Clube & Piscinas", -22.39821, -49.02815), ("Área Verde 69 mil m²", -22.39790, -49.03320)]
    },
    "newvalley": {
        "nome": "New Valley Bild", "cidade": "Bauru - SP", "categoria": "APARTAMENTO",
        "lp": "/new-valley-bild-bauru.html", "mapa3d": "/new-valley-bild-bauru.html#espelho",
        "regiao": "Vila Aviação — Zona Sul de Bauru",
        "desc": "Empreendimento mixed-use da Bild Desenvolvimento na Vila Aviação combinando Torre Residencial (Aptos 68,78 m², Studios 35,25 m² e Lofts Duplex 54,69 m²), Torre Office e Mall comercial no térreo.",
        "lazer": ["Piscina Rooftop", "Coworking", "Academia Completa", "Lavanderia Compartilhada", "Espaço Gourmet", "Mall de Conveniência"],
        "pois": []
    },
    "vittaazure": {
        "nome": "Vitta Azure", "cidade": "Bauru - SP", "categoria": "APARTAMENTO",
        "lp": "/vitta-azure-bauru.html", "mapa3d": "/vitta-azure-bauru.html",
        "regiao": "Zona Sul de Bauru",
        "desc": "Condomínio vertical da Vitta Residencial com apartamentos de 2 dormitórios, varanda, elevador e área de lazer completa na Zona Sul de Bauru.",
        "lazer": ["Piscina Adulto e Infantil", "Salão de Festas", "Churrasqueiras", "Playground", "Portaria 24h"],
        "pois": []
    },
    "lafite": {
        "nome": "LAFITE — Bild Desenvolvimento", "cidade": "Bauru - SP", "categoria": "APARTAMENTO",
        "lp": "/lafite-bauru.html", "mapa3d": "/lafite-bauru.html",
        "regiao": "Jardim Estoril / Zona Sul de Bauru",
        "desc": "Empreendimento vertical de alto padrão da Bild Desenvolvimento em Bauru com plantas amplas, varanda gourmet e lazer completo de clube.",
        "lazer": ["Piscina Adulto e Infantil", "Espaço Gourmet", "Academia", "Salão de Festas", "Playground", "Portaria 24h"],
        "pois": []
    },
    "bllis": {
        "nome": "BLLIS Residencial — Bild", "cidade": "Bauru - SP", "categoria": "APARTAMENTO",
        "lp": "/bllis-bauru.html", "mapa3d": "/bllis-bauru.html",
        "regiao": "Zona Sul de Bauru",
        "desc": "Apartamentos modernos da Bild Desenvolvimento em Bauru (entrega Dez/2027) com plantas inteligentes, varanda gourmet, lazer completo e 63 unidades disponíveis.",
        "lazer": ["Piscina", "Espaço Gourmet", "Fitness", "Coworking", "Pet Place", "Portaria 24h"],
        "pois": []
    },
    "unic": {
        "nome": "UNIC Residence — Vitta (Frente à UNESP)", "cidade": "Bauru - SP", "categoria": "APARTAMENTO",
        "lp": "/unic-bauru.html", "mapa3d": "/unic-bauru.html",
        "regiao": "Em frente à UNESP — Bauru - SP",
        "desc": "Apartamentos da Vitta Residencial em frente à UNESP Bauru com altíssimo potencial de locação estudantil e Airbnb, Tour Virtual 360º, lazer completo e financiamento facilitado.",
        "lazer": ["Piscina Adulto e Infantil", "Salão de Festas", "Churrasqueiras", "Brinquedoteca", "Praça Convivência", "Portaria 24h"],
        "pois": []
    },
    "villadumont": {
        "nome": "Residencial Villa Dumont I — Z Incorporações", "cidade": "Bauru - SP", "categoria": "CONDOMINIO_FECHADO",
        "lp": "/villa-dumont-bauru.html", "mapa3d": "/villa-dumont-3d.html",
        "regiao": "Av. Mário Ranieri, 4-195 — Jardim Shangri-Lá, Bauru",
        "desc": "Condomínio fechado de alto padrão PRONTO PARA CONSTRUIR com 174 lotes de 601 a 790 m², 90.000 m² de mata preservada, Ponte sobre o Vale, portaria biométrica 24h e quadras de tênis.",
        "lazer": ["90.000 m² de Mata Nativa", "Ponte sobre o Vale", "Quadras de Tênis", "Quadra Poliesportiva", "Portaria 24h Biométrica", "32 Câmeras"],
        "pois": []
    },
    "villadeleon": {
        "nome": "Residencial Villa de León I — Z Incorporações", "cidade": "Piratininga - SP", "categoria": "CONDOMINIO_FECHADO",
        "lp": "/villa-de-leon-bauru.html", "mapa3d": "/villa-de-leon-3d.html",
        "regiao": "Rod. SP-225 Km 243+530 — Ao lado de Alphaville e Lago Sul",
        "desc": "Condomínio fechado PRONTO PARA CONSTRUIR da Z Incorporações / Zopone com 355.280 m², +58.000 m² de área verde, clube completo entregue (piscinas, salão, gourmet, academia Movement, quadras) e portaria 24h biométrica.",
        "lazer": ["Piscinas Adulto e Infantil", "Salão de Festas Mobiliado", "Espaço Gourmet", "Academia Movement", "Quadra Poliesportiva e Areia", "Portaria Biométrica 24h"],
        "pois": []
    },
    "villadeleon2": {
        "nome": "Residencial Villa de León II — Z Incorporações", "cidade": "Piratininga - SP", "categoria": "CONDOMINIO_FECHADO",
        "lp": "/villa-de-leon-2-bauru.html", "mapa3d": "/villa-de-leon-2-3d.html",
        "regiao": "Rod. SP-225 Km 243+530 — Ao lado do Villa de León I",
        "desc": "Condomínio fechado de alto padrão da Z Incorporações / Zopone com 431 lotes residenciais (291 a 337,50 m²), piscinas, salão de festas, academia panorâmica, quadras, playground, Pet Place e portaria biométrica 24h.",
        "lazer": ["Piscinas Adulto e Infantil", "Salão de Festas", "Academia Panorâmica", "Quadras Esportivas", "Pet Place", "Portaria Biométrica 24h"],
        "pois": []
    },
    "horizon": {
        "nome": "Horizon Residencial — Construtora Dinâmica (Vila Aviação)", "cidade": "Bauru - SP", "categoria": "APARTAMENTO",
        "lp": "/horizon-bauru.html", "mapa3d": "/horizon-bauru.html",
        "regiao": "Vila Aviação — Rua das Festas, 2-26 (esquina Rua Severino Lins)",
        "desc": "Torre única de 19 pavimentos pronta para morar (entregue em Nov/2025) na Vila Aviação em Bauru/SP. Últimas 6 unidades de 74 m² (3 Dorms c/ Suíte), Varanda Grill, Smart-ban, PEX e Horizon Mall com 6 lojas no térreo.",
        "lazer": ["Piscina com Raia e Deck Molhado", "Solarium Panorâmico", "Pub&Grill com Sinuca", "Academia & Funcional", "Espaço Gourmet & Churrasqueira", "Salão de Festas & Coworking", "Horizon Mall (6 Lojas)", "Lavanderia & Market Place Buy Self"],
        "itens": ["Pronto para Morar (Matrícula 137.058)", "Sistema Smart-ban & PEX", "Energia Fotovoltaica & Gerador a Gás", "Bike Share Elétrica & Pet Care", "Negociação Private sob Consulta"],
        "pois": []
    },
    "citytowerstwo": {
        "nome": "City Towers Two — Z Incorporações (Altíssimo Padrão)", "cidade": "Bauru - SP", "categoria": "APARTAMENTO",
        "lp": "/city-towers-two-bauru.html", "mapa3d": "/city-towers-two-bauru.html",
        "regiao": "Zona Sul — Antigo Clube Luso-Brasileiro (Rua Gustavo Maciel / Rua Luso-Brasileira)",
        "desc": "Condomínio residencial de altíssimo padrão pronto para morar no Complexo Mixed-Use City Towers na Zona Sul de Bauru. Coberturas Duplex 259,02 m² com SPA, Gardens até 373,88 m², Apartamento Decorado 15-B e lazer All Inclusive com 29+ itens.",
        "itens": ["Pronto para Morar", "Porcelanato Portinari & Metais Deca", "Persianas Elétricas & Automação", "Ponto Individual Carro Elétrico", "Espaço Wellness + Beach Tennis + Wine Bar", "Depósito Privativo c/ Matrícula Independente"],
        "pois": []
    },
    "citymall2": {
        "nome": "City Mall Bauru — Fase 2 (Locação Comercial)", "cidade": "Bauru - SP", "categoria": "COMERCIAL",
        "lp": "/city-mall-bauru.html", "mapa3d": "/city-mall-bauru.html",
        "regiao": "Zona Sul — Rua Gustavo Maciel esquina Rua Wilson Monteiro Bonato (Antigo Clube Luso)",
        "desc": "Open Mall comercial de altíssimo padrão no Complexo City Towers Bauru. Lojas de 167,84 m² a 395,88 m² com layouts flexíveis (5 lojas ou 3 flagships), calçadão de 5 metros, 37 vagas cobertas no subsolo e público cativo de +600 unidades.",
        "itens": ["Open Mall Mixed-Use", "Calçadão Frontal de 5 Metros", "37 Vagas Cobertas Rotativas", "Layout Flexível 5 Lojas ou 3 Flagships", "Público Cativo +500 Aptos & City Offices"],
        "pois": []
    },
    "citytowers": {
        "nome": "City Towers One — Z Incorporações (Altíssimo Padrão)", "cidade": "Bauru - SP", "categoria": "APARTAMENTO",
        "lp": "/city-towers-bauru.html", "mapa3d": "/city-towers-bauru.html",
        "regiao": "Zona Sul — Av. Getúlio Vargas / Rua Gustavo Maciel (Antigo Clube Luso)",
        "desc": "1º Complexo Mixed-Use de altíssimo padrão de Bauru (18.000 m²) com assinatura Fernando Rivaben, Benedito Abbud e Marcos Caracho. Garden exclusivo 138,96 m² e lojas comerciais no City Mall (269 a 383 m²) sob consulta.",
        "lazer": ["City Mall Open Mall", "Guarita Blindada 24h", "Piscinas com Deck Molhado e Hidro", "SPA e Sauna Seca", "Cinema e Jogos", "Car Wash e Carro Elétrico"],
        "pois": []
    },
    "mercadaogourmet": {
        "nome": "Mercadão Gourmet Bauru", "cidade": "Bauru - SP", "categoria": "COMERCIAL",
        "lp": "/mercadao-gourmet-bauru.html", "mapa3d": "/mercadao-gourmet-bauru.html",
        "regiao": "Polo Gastronômico e Comercial de Bauru",
        "desc": "Centro gastronômico e comercial planejado para operações de alimentação, empórios, cafés e serviços com alto fluxo de visitantes.",
        "lazer": ["Praça Gastronômica", "Estacionamento Amplo", "Segurança 24h", "Fluxo Qualificado"],
        "pois": []
    }
}

def auto_meta_for_launch(k, lots):
    """Fallback automático zero-config para qualquer novo empreendimento adicionado no futuro."""
    if k in CONDO_META:
        return CONDO_META[k]
    sample = lots[0] if lots else {}
    has_andar = any(x.get("andar") for x in lots[:10])
    has_prod = any(str(x.get("prod") or "").lower() in ("apto68", "studio35", "duplex54", "sala", "loja", "apto", "studio") for x in lots[:10])
    tipo_raw = str(sample.get("tipo") or "").lower()
    if "sobrado" in tipo_raw or "casa" in tipo_raw or "duplex" in k.lower():
        cat = "CONDOMINIO_CASAS"
        desc = f"Condomínio residencial de casas em Bauru e região com infraestrutura completa de lazer e segurança 24h."
    elif has_andar or has_prod or "apto" in tipo_raw or "apartamento" in tipo_raw:
        cat = "APARTAMENTO"
        desc = f"Empreendimento vertical moderno em Bauru com plantas inteligentes, lazer completo e localização estratégica."
    elif "sala" in tipo_raw or "loja" in tipo_raw or "comercial" in k.lower() or "mercadao" in k.lower():
        cat = "COMERCIAL"
        desc = f"Empreendimento comercial planejado em Bauru com alta visibilidade e potencial de rentabilidade."
    else:
        cat = "CONDOMINIO_FECHADO"
        desc = f"Condomínio fechado de lotes em Bauru e região com portaria 24h, área verde e lazer completo."
    nome = _title_pt(k.replace("_", " ").replace("-", " "))
    return {
        "nome": nome, "cidade": "Bauru - SP", "categoria": cat,
        "lp": f"/{safe_slug(k)}-bauru.html", "mapa3d": "",
        "regiao": "Bauru e Região - SP", "desc": desc,
        "lazer": ["Portaria 24h", "Área de Lazer Completa", "Segurança Planejada"], "pois": []
    }

def _haversine_m(lat1, lon1, lat2, lon2):
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return int(round(2 * r * math.asin(min(1.0, math.sqrt(a)))))

def _stable_idx(key_str, mod):
    h = int(hashlib.md5(key_str.encode("utf-8")).hexdigest()[:8], 16)
    return h % max(1, mod)

INTENT_ANGLES = [
    ("familia", "Ideal para Moradia Familiar", "Projeto pensado para famílias que priorizam segurança 24h, convívio ao ar livre e rotina tranquila com acesso rápido aos principais serviços."),
    ("investimento", "Oportunidade de Valorização", "Unidade estratégica no eixo de expansão imobiliária de Bauru, combinando condição direta de tabela e forte potencial de liquidez na entrega."),
    ("arquitetura", "Potencial Arquitetônico & Planta", "Dimensões equilibradas que permitem ótimo aproveitamento solar, ventilação cruzada e layout funcional com excelente relação custo-benefício."),
    ("lazer", "Estilo de Vida & Bem-Estar", "Acesso facilitado à estrutura completa de lazer, esportes e áreas verdes, elevando a qualidade de vida no dia a dia."),
    ("mobilidade", "Localização & Acesso Rápido", "Inserido em região de mobilidade ágil, conectando tranquilidade residencial aos principais centros comerciais e avenidas de Bauru."),
    ("liquidez", "Condição Comercial & Patrimônio", "Excelente relação entre valor do metro quadrado, fluxo de pagamento facilitado e solidez patrimonial a médio e longo prazo."),
]

def build_unique_launch_item(k, meta, lot, idx_in_condo, cohort_stats, neighbor_links):
    q = str(lot.get("q") or "").strip().upper()
    l_raw = str(lot.get("l") or "").strip()
    l_num_str = re.sub(r"\D", "", l_raw)
    l_pad = l_num_str.zfill(2) if l_num_str else l_raw
    cat = meta.get("categoria") or "CONDOMINIO_FECHADO"
    prod = str(lot.get("prod") or "").lower()
    andar = int(lot.get("andar") or 0)
    fase = lot.get("fase")
    entrega = str(lot.get("entrega") or "")
    area = float(lot.get("m") or 0)
    val = float(lot.get("v") or 0)
    va = float(lot.get("va") or val)
    ent = float(lot.get("e") or 0)
    plano = str(lot.get("p") or "")
    sub_t = str(lot.get("t") or "").strip()
    quartos = int(lot.get("quartos") or 0)
    suites = int(lot.get("suites") or 0)
    vagas = int(lot.get("vagas") or 0)
    slug = safe_slug(f"{k}-q{q}-l{l_pad}")

    # 1. Classify unit type automatically (never call an apartment or house a "Lote"!)
    if cat == "APARTAMENTO" or andar > 0 or prod in ("apto68", "studio35", "duplex54", "sala", "loja"):
        if prod == "loja" or "loja" in sub_t.lower():
            tipo = "Loja Comercial"
            unit_short = f"Loja {l_raw.replace('L', '').lstrip('0') or l_raw} (Térreo Mall)"
        elif prod == "sala" or "sala" in sub_t.lower():
            tipo = "Sala Comercial"
            unit_short = f"Sala {l_raw.replace('S', '')} ({andar}º Andar)" if andar else f"Sala {l_raw}"
        elif prod == "studio35" or "studio" in sub_t.lower():
            tipo = "Studio"
            unit_short = f"Studio {l_raw} ({andar}º Andar)" if andar else f"Studio {l_raw}"
        elif prod == "duplex54" or "duplex" in sub_t.lower():
            tipo = "Loft Duplex"
            unit_short = f"Loft Duplex {l_raw} ({andar}º Andar)" if andar else f"Loft Duplex {l_raw}"
        else:
            tipo = "Apartamento"
            unit_short = f"Apto {l_raw} ({andar}º Andar)" if andar else f"Apto {l_raw}"
    elif cat == "CONDOMINIO_CASAS":
        tipo = "Casa Duplex"
        unit_short = f"Casa {l_pad}" + (f" (Fase {fase} • {entrega})" if fase else "")
    elif cat == "COMERCIAL":
        tipo = "Ponto Comercial"
        unit_short = f"Unidade {q}-{l_pad}"
    else:
        tipo = "Terreno"
        unit_short = f"Quadra {q} Lote {l_pad}"

    # 2. Cohort price/m2 comparison (unique quantitative insight!)
    pm2 = round(val / area, 2) if (val > 0 and area > 0) else 0
    avg_pm2 = cohort_stats.get("avg_pm2", 0)
    q_avg_pm2 = cohort_stats.get("by_q", {}).get(q, avg_pm2)
    pm2_note = ""
    if pm2 > 0 and avg_pm2 > 0:
        diff_pct = (pm2 - avg_pm2) / avg_pm2 * 100.0
        if diff_pct <= -2.0:
            pm2_note = f"R$ {int(round(pm2)):,}/m² ({abs(diff_pct):.1f}% abaixo da média de R$ {int(round(avg_pm2)):,}/m² do empreendimento)".replace(",", ".")
        elif diff_pct >= 2.0:
            pm2_note = f"R$ {int(round(pm2)):,}/m² (posição diferenciada na {q}, +{diff_pct:.1f}% sobre a média geral)".replace(",", ".")
        else:
            pm2_note = f"R$ {int(round(pm2)):,}/m² (alinhado à média da tabela oficial de R$ {int(round(avg_pm2)):,}/m²)".replace(",", ".")

    # 3. Spatial / Floor / Position Fingerprint (unique per unit!)
    pos_facts = []
    lat, lng = lot.get("lat"), lot.get("lng")
    if lat and lng and meta.get("pois"):
        dists = []
        for pname, plat, plng in meta["pois"]:
            dm = _haversine_m(float(lat), float(lng), plat, plng)
            if 10 <= dm <= 3500:
                dists.append(f"{dm}m da {pname}" if pname.startswith(("Portaria", "Praia", "Praça", "Área")) else f"{dm}m do {pname}")
        if dists:
            pos_facts.append("Distâncias reais por GPS: " + " • ".join(dists) + ".")
    if andar > 0:
        if andar <= 4:
            pos_facts.append(f"Localizado no {andar}º andar (pavimento baixo: acesso rápido de elevador/escada e praticidade diária).")
        elif andar <= 10:
            pos_facts.append(f"Localizado no {andar}º andar (altura intermediária: equilíbrio ideal entre silêncio, luminosidade e conforto térmico).")
        else:
            pos_facts.append(f"Localizado no {andar}º andar (andar alto: vista livre, ventilação privilegiada e maior privacidade).")
    elif cat in ("CONDOMINIO_FECHADO", "LOTEAMENTO_FECHADO"):
        l_int = int(l_num_str) if l_num_str.isdigit() else 1
        q_count = cohort_stats.get("count_q", {}).get(q, 1)
        if area >= 360:
            pos_facts.append(f"Terreno amplo de {area:g} m² na Quadra {q} — ideal para residência térrea espaçosa com área gourmet e piscina.")
        elif area >= 300:
            pos_facts.append(f"Terreno acima do padrão ({area:g} m²) na Quadra {q} — excelente frente e recuos para projetos modernos térreos ou sobrados.")
        else:
            pos_facts.append(f"Terreno de {area:g} m² na Quadra {q} (posição {l_pad} entre {q_count} unidades ativas na quadra) — medida inteligente com menor custo de construção e condomínio.")
    elif cat == "CONDOMINIO_CASAS":
        pos_facts.append(f"Planta de {area:g} m² ({sub_t}) com entrega prevista em {entrega or 'etapa programada'} e acesso imediato ao Resort Guestier Club.")

    # 4. Deterministic Search-Intent Angle Rotation (avoids duplicate titles/H1/descriptions across identical lots!)
    angle_key, angle_label, angle_copy = INTENT_ANGLES[_stable_idx(slug, len(INTENT_ANGLES))]
    lazer_list = meta.get("lazer") or []
    # Pick 3 distinct leisure highlights rotated per unit
    l_shift = _stable_idx(slug + "_lz", max(1, len(lazer_list)))
    lazer_pick = [lazer_list[(l_shift + i) % len(lazer_list)] for i in range(min(3, len(lazer_list)))]

    # Build distinct, zero-truncation SEO Title (<= 62 chars) & H1
    area_txt = f"{int(round(area))}m²" if area else ""
    short_condo = meta["nome"].replace(" Ecoliving Residence", "").replace(" Parque Residencial", "").replace(" Residencial Boutique", "").replace(" Casas Duplex", " Duplex")
    u_tiny = unit_short.split("(")[0].strip().replace("Quadra ", "Q").replace(" Lote ", "-L")
    if angle_key == "familia":
        cand = f"{u_tiny} {area_txt} no {short_condo} • Moradia"
    elif angle_key == "investimento":
        cand = f"{u_tiny} ({area_txt}) {short_condo} • Investir"
    elif angle_key == "arquitetura":
        cand = f"{u_tiny} {area_txt} • {short_condo} | Planta"
    elif angle_key == "lazer":
        cand = f"{u_tiny} no {short_condo} ({area_txt}) | Lazer"
    elif angle_key == "mobilidade":
        cand = f"{u_tiny} ({area_txt}) {short_condo} — Bauru"
    else:
        cand = f"{short_condo} {u_tiny} ({area_txt}) | Guild"
    cand = re.sub(r"\s+", " ", cand).strip()
    if len(cand) > 62:
        cand = cand[:62].rsplit(" ", 1)[0].rstrip("•-|— ")
    seo_title = cand

    h1 = f"{meta['nome']} — {unit_short} ({area:g} m²)" if area else f"{meta['nome']} — {unit_short}"

    # Distinct Meta Description (<= 160 chars)
    desc_bits = [f"{unit_short} ({area:g} m²) no {meta['nome']} ({meta['cidade']})."]
    if val > 0:
        desc_bits.append(f"Tabela {brl(val)}" + (f" ou à vista {brl(va)}." if va and va < val else "."))
    if pos_facts:
        desc_bits.append(pos_facts[0])
    else:
        desc_bits.append(angle_copy)
    seo_desc = " ".join(desc_bits)
    if len(seo_desc) > 160:
        seo_desc = seo_desc[:157].rstrip() + "..."

    _is_private = bool(lot.get("hidePrice")) or k in ("citytowers", "citytowerstwo", "citymall2", "horizon")
    if _is_private:
        val = 0
        va = 0

    # Rich Multi-Paragraph Unique Body Description
    _val_para = (
        f"Atendimento Private: valores e condições do {unit_short} são apresentados exclusivamente sob consulta com a GUILD IMOB." + (f" {plano}" if plano else "")
        if _is_private else
        f"Análise de valor: tabela oficial de {brl(val)}" + (f" (à vista {brl(va)})" if va and va < val else "") + (f" — {pm2_note}." if pm2_note else ".") + (f" {plano}" if plano else "")
    )
    body_parts = [
        f"{angle_label}: {unit_short} com {area:g} m² no {meta['nome']}, localizado em {meta['regiao']} ({meta['cidade']}).",
        " ".join(pos_facts) if pos_facts else angle_copy,
        _val_para,
        f"Destaques de infraestrutura próximos: {', '.join(lazer_pick)}. {meta['desc']}" if lazer_pick else meta["desc"],
    ]

    # Unit-specific FAQs (rendered visibly + FAQPage JSON-LD!)
    _faq_val_ans = (
        f"O {unit_short} ({area:g} m²) no {meta['nome']} possui negociação Private sob consulta diretamente com a GUILD IMOB. " + (plano if plano else "Solicite o dossiê completo e agende visita.")
        if _is_private else
        f"Na tabela vigente, o {unit_short} ({area:g} m²) tem valor de {brl(val)}" + (f" com opção à vista de {brl(va)}" if va and va < val else "") + (f" e entrada de referência a partir de {brl(ent)}" if ent > 0 else "") + ". Consulte a GUILD IMOB para simulação personalizada."
    )
    faqs = [
        (
            f"Qual o valor e condição do {unit_short} no {meta['nome']}?",
            _faq_val_ans
        ),
        (
            f"Qual o diferencial de posição do {unit_short}?",
            (" ".join(pos_facts) + " " + angle_copy).strip()
        ),
        (
            f"Quais itens de lazer o {meta['nome']} oferece em {meta['cidade']}?",
            f"O empreendimento conta com {', '.join(lazer_list[:6])}, além de localização estratégica em {meta['regiao']}."
        ),
    ]

    if lot.get("customTitle"):
        titulo = str(lot.get("customTitle"))
    if lot.get("customDesc"):
        desc = str(lot.get("customDesc"))
    if lot.get("hidePrice") or k in ("citytowers", "citytowerstwo", "citymall2", "horizon"):
        val = 0
        val_av = 0
    _tipo_ov = str(lot.get("tipo") or "").strip()
    _fin_ov = str(lot.get("finalidade") or "").strip().upper()
    return {
        "tipo": tipo,
        "titulo": h1,
        "seoTitle": seo_title,
        "seoDesc": seo_desc,
        "bairro": meta["nome"],
        "cidade": meta["cidade"],
        "valor": val,
        "valorAVista": va,
        "areaTerreno": area if cat in ("CONDOMINIO_FECHADO", "LOTEAMENTO_FECHADO") else 0,
        "areaConstruida": area if cat not in ("CONDOMINIO_FECHADO", "LOTEAMENTO_FECHADO") else 0,
        "quartos": quartos,
        "suites": suites,
        "vagas": vagas,
        "descricao": "\n\n".join([p for p in body_parts if p.strip()]),
        "angleLabel": angle_label,
        "pm2Note": pm2_note,
        "posFacts": pos_facts,
        "faqs": faqs,
        "lpUrl": meta.get("lp") or "",
        "mapa3dUrl": meta.get("mapa3d") or "",
        "neighbors": neighbor_links,
        "lat": lat,
        "lng": lng,
    }

def brl(val):
    try:
        n = float(val or 0)
        if n <= 0:
            return ""
        s = f"{n:,.0f}".replace(",", ".")
        return f"R$ {s}"
    except Exception:
        return ""

def clean_mojibake(s):
    s = str(s or "").strip()
    for a, b in [("TÃ©rrea", "Térrea"), ("ChÃ¡cara", "Chácara"), ("CondomÃ­nio", "Condomínio"),
                 ("Ã¡", "á"), ("Ã©", "é"), ("Ã­", "í"), ("Ã³", "ó"), ("Ãº", "ú"), ("Ã£", "ã"), ("Ãµ", "õ"), ("Ã§", "ç")]:
        s = s.replace(a, b)
    return s

def safe_slug(s):
    s = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(s or "").strip().lower()).strip("-")
    return s[:90]

def make_seo_title(item):
    if item.get("seoTitle"):
        return str(item["seoTitle"]).strip()[:62]
    tipo = clean_mojibake(item.get("tipo") or "Imóvel")
    raw_b = clean_mojibake(item.get("bairro") or "Bauru")
    b_parts = [p.strip() for p in raw_b.split("—") if p.strip()]
    bairro = next((p for p in b_parts if p.lower() not in ("em condomínio", "em condominio", "condomínio", "condominio")), b_parts[0] if b_parts else "Bauru")
    is_land = any(w in tipo.lower() for w in ("terreno", "lote", "área", "area", "gleba"))
    area = int(float(item.get("areaConstruida") or item.get("areaTerreno") or 0))
    suites = int(item.get("suites") or 0)
    quartos = int(item.get("quartos") or 0)
    if is_land:
        det = f"{area}m²" if area > 0 else ""
    elif suites > 0:
        det = "1 Suíte" if suites == 1 else f"{suites} Suítes"
    elif quartos > 0:
        det = "1 Quarto" if quartos == 1 else f"{quartos} Quartos"
    else:
        det = f"{area}m²" if area > 0 else ""
    prep = "na" if bairro.lower().startswith(("vila ", "quinta ", "chácara", "chacara", "fazenda ")) else "em"
    parts = [p for p in [tipo, det, f"{prep} {bairro}" if bairro else ""] if p]
    t = " ".join(parts)
    suffix = " | Guild Imob"
    if len(t) + len(suffix) <= 62:
        t = t + suffix
    return t[:62].strip()

def make_seo_desc(item):
    if item.get("seoDesc"):
        return str(item["seoDesc"]).strip()[:160]
    tipo = clean_mojibake(item.get("tipo") or "Imóvel")
    bairro = clean_mojibake(item.get("bairro") or "Bauru")
    cidade = clean_mojibake(item.get("cidade") or "Bauru - SP")
    area = item.get("areaConstruida") or item.get("areaTerreno") or 0
    val_txt = brl(item.get("valor"))
    base = f"{tipo} à venda em {bairro} ({cidade})"
    if area:
        base += f" com {area}m²"
    if val_txt:
        base += f" por {val_txt}"
    extra = clean_mojibake(item.get("descricao") or "").replace("\n", " ").strip()
    extra = re.sub(r"\s+", " ", extra)
    if extra:
        base += f". {extra}"
    else:
        base += ". Curadoria exclusiva GUILD IMOB (CRECI J-50143). Simule e agende sua visita."
    return (base[:157].rstrip() + "...") if len(base) > 160 else base


CONDO_LAZER_SEO = {
    "guestier": ["Portaria 24h", "Praia Privativa", "Acqua Park", "Piscina c/ Bar Molhado", "Spa & Sauna", "Arena Beach Tennis", "Quadra de Tênis", "Cinema ao Ar Livre", "Restaurante Temático", "Trilha de Caminhada"],
    "harmonis": ["Portaria 24h", "5 Clubes Exclusivos", "Clube de Golfe", "Clube dos Lagos (Pesca)", "Clube Reserve", "Clube Social & Restaurante", "Clube Sports", "Parque Urbano 240 mil m²", "Rede Elétrica Subterrânea"],
    "tambore": ["Portaria 24h", "Clube 7 mil m²", "Piscina Raia 25m", "Academia Fitness", "Salão de Festas Gourmet", "Quadras de Tênis", "Quadra Poliesportiva", "Campo de Futebol", "Ciclovia"],
    "alphaville": ["Portaria 24h", "Clube Completo", "Piscina Adulto/Infantil", "Academia", "Salão de Festas", "Quadra de Tênis", "Quadra Poliesportiva", "Campo de Futebol"],
    "lago sul": ["Portaria 24h", "Lago Contemplativo", "Pista de Caminhada", "Quadra de Tênis", "Quadra Poliesportiva", "Salão de Festas", "Academia"],
    "villaggio": ["Portaria 24h", "Salão de Festas", "Quadra Poliesportiva", "Quadra de Tênis", "Playground", "Pista de Caminhada", "Área Verde"],
    "terre di toscana": ["Portaria 24h", "Piscinas", "Sauna", "Academia", "Salão de Festas", "Beach Tennis", "Quadra de Tênis", "Coworking", "Área Verde 40 mil m²"],
    "spazio verde": ["Portaria 24h", "Piscina", "Academia", "Salão de Festas", "Espaço Gourmet", "Quadra de Tênis", "Playground"],
    "terracota": ["Portaria 24h", "Piscinas Climatizadas", "Market 24h", "Espaço Food Truck", "Academia Completa", "Salão de Festas", "Beach Tennis", "Quadra de Tênis", "Pet Place", "Pista de Caminhada 3 km"],
    "new valley": ["Piscina Rooftop", "Coworking", "Academia Completa", "Lavanderia", "Espaço Gourmet", "Mall Térreo", "Portaria 24h"],
    "vitta azure": ["Piscina", "Salão de Festas", "Churrasqueiras", "Playground", "Elevador", "Portaria 24h"],
    "recanto dos nobres": ["Portaria 24h", "Ronda Noturna", "Poço Artesiano", "Área de Lazer", "Área Verde Preservada"],
    "villa de leon": ["Portaria 24h", "Área de Lazer Completa", "Piscina", "Salão de Festas", "Quadras Esportivas", "Área Verde"],
    "vale do igapo": ["Portaria 24h", "Lagos", "Clube Social", "Quadras Esportivas", "Área Verde Preservada"],
}

FAVICON_HEAD = f"""  <link rel="icon" type="image/png" sizes="48x48" href="{SITE_URL}/favicon-48x48.png">
  <link rel="icon" type="image/png" sizes="96x96" href="{SITE_URL}/favicon-96x96.png">
  <link rel="icon" type="image/png" sizes="192x192" href="{SITE_URL}/favicon.png">
  <link rel="shortcut icon" href="{SITE_URL}/favicon.ico">
  <link rel="apple-touch-icon" sizes="180x180" href="{SITE_URL}/apple-touch-icon.png">
  <link rel="manifest" href="{SITE_URL}/site.webmanifest">"""

BASE_SEO_CSS = """
  :root{--bg:#060D1A;--card:rgba(11,21,40,.9);--gold:#D4AF37;--gold2:#F3E5AB;--em:#34D399;--txt:#F8FAFC;--mut:#94A3B8;--bd:rgba(212,175,55,.26)}
  *{box-sizing:border-box}body{margin:0;font-family:'Plus Jakarta Sans',system-ui,-apple-system,sans-serif;background:radial-gradient(circle at 20% 0%,#11203B,#060D1A 65%);color:var(--txt);line-height:1.55}
  h1,h2,.serif{font-family:'Cormorant Garamond',Georgia,serif;letter-spacing:.015em}
  header{position:sticky;top:0;z-index:50;backdrop-filter:blur(16px);background:rgba(6,13,26,.92);border-bottom:1px solid var(--bd);padding:10px 14px;display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}
  .brand{display:flex;align-items:center;gap:9px;text-decoration:none;color:var(--gold2);font-weight:700;font-size:1.15rem;font-family:'Cormorant Garamond',Georgia,serif}
  .brand img{width:30px;height:30px;border-radius:8px}
  .nav{display:flex;gap:6px;flex-wrap:wrap}.nb{text-decoration:none;color:var(--gold2);border:1px solid var(--bd);border-radius:999px;padding:6px 11px;font-size:.75rem;font-weight:700;background:rgba(11,21,40,.75)}
  .nb-g{background:linear-gradient(135deg,#F3E5AB,#D4AF37,#B58E24);color:#060D1A;border:none}
  main{max-width:920px;margin:0 auto;padding:18px 14px 48px}
  .card{background:var(--card);border:1px solid var(--bd);border-radius:20px;padding:18px;margin-bottom:16px;box-shadow:0 18px 40px rgba(0,0,0,.4)}
  h1{margin:0 0 8px;color:var(--gold2);font-size:clamp(1.5rem,4.5vw,2.2rem);line-height:1.18}
  h2{margin:0 0 10px;color:var(--gold2);font-size:1.3rem}
  .price{color:var(--em);font-size:1.45rem;font-weight:800;margin:8px 0}
  .hero-img{width:100%;max-height:420px;object-fit:cover;border-radius:14px;border:1px solid var(--bd);margin:10px 0}
  .pills{display:flex;gap:7px;flex-wrap:wrap;margin:10px 0}.pill{background:rgba(6,13,26,.82);border:1px solid var(--bd);border-radius:999px;padding:5px 11px;font-size:.76rem;font-weight:700;color:#e2e8f0}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px;margin-top:12px}
  .mini{background:rgba(6,13,26,.8);border:1px solid var(--bd);border-radius:15px;padding:13px;text-decoration:none;color:inherit;display:flex;flex-direction:column;gap:5px}
  .mini img{width:100%;height:150px;object-fit:cover;border-radius:10px}
  .btn{display:inline-flex;align-items:center;justify-content:center;gap:7px;padding:11px 16px;border-radius:12px;font-weight:800;font-size:.86rem;text-decoration:none}
  .btn-g{background:linear-gradient(135deg,#F3E5AB,#D4AF37,#B58E24);color:#060D1A}.btn-e{background:linear-gradient(135deg,#34D399,#10B981,#059669);color:#04120C}
  .kpi-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:9px;margin:12px 0}
  .kpi{background:rgba(6,13,26,.82);border:1px solid var(--bd);border-radius:13px;padding:11px;text-align:center}
  .kpi small{display:block;font-size:.68rem;color:var(--mut);text-transform:uppercase;font-weight:700}.kpi strong{font-size:1.05rem;color:var(--gold2)}
  .faq h3{margin:10px 0 4px;font-size:.92rem;color:#fff}.faq p{margin:0 0 8px;font-size:.82rem;color:#cbd5e1}
  .bc{font-size:.74rem;color:var(--mut);margin-bottom:10px}.bc a{color:var(--gold2);text-decoration:none}
  .rel-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px;margin-top:10px}
  .rel-item{background:rgba(6,13,26,.78);border:1px solid var(--bd);border-radius:12px;padding:10px 12px;text-decoration:none;color:var(--txt);font-size:.82rem}
  .rel-item strong{display:block;color:var(--gold2);margin-bottom:2px}
  footer{max-width:920px;margin:0 auto;padding:0 14px 36px;display:flex;gap:7px;flex-wrap:wrap;justify-content:center}
"""

def _norm_txt(s):
    import unicodedata
    s = unicodedata.normalize("NFD", str(s or "").lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn").strip()

def _title_pt(s):
    s = re.sub(r"\s*-\s*$", "", str(s or "").strip()).lower()
    minor = {"de", "da", "do", "dos", "das", "e", "em", "no", "na"}
    roman = {"i": "I", "ii": "II", "iii": "III", "iv": "IV"}
    out = []
    for i, w in enumerate(s.split()):
        if w in roman: out.append(roman[w])
        elif i > 0 and w in minor: out.append(w)
        else: out.append(w.capitalize())
    return " ".join(out)

def _seo_header():
    return f"""<header>
  <a class="brand" href="{SITE_URL}/"><img src="{SITE_URL}/favicon-48x48.png" alt="GUILD IMOB"><span>GUILD IMOB</span></a>
  <div class="nav">
    <a class="nb" href="{SITE_URL}/">🏠 Imóveis</a>
    <a class="nb" href="{SITE_URL}/quanto-vale-meu-imovel-bauru.html">💰 Avaliador</a>
    <a class="nb" href="{SITE_URL}/construir-ou-comprar-bauru.html">🏗️ Construir</a>
    <a class="nb nb-g" href="{SITE_URL}/#anunciar">🏛️ Anunciar Grátis</a>
  </div>
</header>"""

def _seo_footer():
    return f"""<footer>
  <a class="nb" href="{SITE_URL}/">🏠 Catálogo GUILD IMOB</a>
  <a class="nb" href="{SITE_URL}/harmonis-bauru.html">🌿 Harmonis Parque Residencial</a>
  <a class="nb" href="{SITE_URL}/guestier-3-bauru.html">🏖️ Guestier Boutique III</a>
  <a class="nb" href="{SITE_URL}/guestier-duplex-bauru.html">🏡 Guestier Casas Duplex</a>
  <a class="nb" href="{SITE_URL}/terracota-bauru.html">🌿 Terracota Ecoliving</a>
  <a class="nb" href="{SITE_URL}/new-valley-bild-bauru.html">🏢 New Valley Bild</a>
  <a class="nb" href="{SITE_URL}/vitta-azure-bauru.html">🏙️ Vitta Azure</a>
  <a class="nb" href="{SITE_URL}/mercadao-gourmet-bauru.html">🍷 Mercadão Gourmet</a>
  <a class="nb" href="{SITE_URL}/quanto-vale-meu-imovel-bauru.html">💰 Quanto Vale Meu Imóvel</a>
  <a class="nb" href="{SITE_URL}/construir-ou-comprar-bauru.html">🏗️ Construir ou Comprar</a>
  <a class="nb" href="{SITE_URL}/carro-como-entrada-imovel-bauru.html">🚗 Carro FIPE na Entrada</a>
  <a class="nb" href="{SITE_URL}/imovel-ou-renda-fixa-bauru.html">📈 Imóvel vs CDI</a>
  <a class="nb" href="{SITE_URL}/simulador-financiamento-itbi-bauru.html">🏦 Financiamento + ITBI</a>
  <a class="nb" href="{SITE_URL}/simulador-permuta-bauru.html">🔄 Permuta</a>
  <a class="nb" href="{SITE_URL}/preco-metro-quadrado-bauru.html">📊 Ranking m² Bauru</a>
  <a class="nb" href="{SITE_URL}/anunciar-imovel-gratis-bauru.html">🏛️ Anunciar Grátis</a>
</footer>"""

def render_static_html(item, slug, bairro_slug=""):
    title = make_seo_title(item)
    desc = make_seo_desc(item)
    page_url = f"{SITE_URL}/imovel/{slug}/"
    target_url = f"{SITE_URL}/?imovel={slug}"
    h1 = clean_mojibake(item.get("titulo") or title)
    val = float(item.get("valor") or item.get("valorAVista") or 0)
    val_str = brl(val)
    bairro = _title_pt(clean_mojibake(item.get("bairro") or "Bauru").split("—")[0].strip())
    cidade = clean_mojibake(item.get("cidade") or "Bauru - SP")
    body_desc = clean_mojibake(item.get("descricao") or desc)
    img = str(item.get("cover") or "").strip()
    if not img or img.startswith("data:"):
        img = f"{SITE_URL}/favicon.png"

    area = float(item.get("areaConstruida") or item.get("area") or 0)
    terreno = float(item.get("areaTerreno") or 0)
    quartos = int(float(item.get("quartos") or 0))
    suites = int(float(item.get("suites") or 0))
    vagas = int(float(item.get("vagas") or 0))
    pills = []
    if item.get("angleLabel"): pills.append(f"✨ {item['angleLabel']}")
    if area > 0: pills.append(f"📐 {area:g} m² privativos")
    if terreno > 0: pills.append(f"🗺️ {terreno:g} m² terreno")
    if quartos > 0: pills.append(f"🛏️ {quartos} {'quarto' if quartos==1 else 'quartos'}")
    if suites > 0: pills.append(f"👑 {suites} {'suíte' if suites==1 else 'suítes'}")
    if vagas > 0: pills.append(f"🚗 {vagas} {'vaga' if vagas==1 else 'vagas'}")

    ld = {
        "@context": "https://schema.org",
        "@type": "RealEstateListing",
        "name": h1,
        "description": desc,
        "url": page_url,
        "image": img,
        "address": {"@type": "PostalAddress", "addressLocality": cidade, "addressRegion": "SP", "addressCountry": "BR"}
    }
    if item.get("lat") and item.get("lng"):
        ld["geo"] = {"@type": "GeoCoordinates", "latitude": float(item["lat"]), "longitude": float(item["lng"])}
    if val > 0:
        ld["offers"] = {"@type": "Offer", "price": int(round(val)), "priceCurrency": "BRL", "availability": "https://schema.org/InStock"}

    extra_ld_tags = ""
    faqs = item.get("faqs") or []
    if faqs:
        faq_ld = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faqs
            ]
        }
        extra_ld_tags += f'\n  <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>'

    yt_id = str(item.get("youtubeId") or "").strip()
    yt_shorts = bool(item.get("youtubeShorts"))
    has_360 = bool(item.get("hasTour360"))
    if has_360: pills.append("🌐 Tour Virtual 360°")
    if yt_id: pills.append("🎬 Vídeo do Imóvel")
    yt_embed_html = ""
    if yt_id:
        v_ld = {
            "@context": "https://schema.org",
            "@type": "VideoObject",
            "name": f"Vídeo — {h1}",
            "description": desc,
            "thumbnailUrl": f"https://i.ytimg.com/vi/{yt_id}/hqdefault.jpg",
            "uploadDate": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "embedUrl": f"https://www.youtube.com/embed/{yt_id}",
            "contentUrl": f"https://www.youtube.com/watch?v={yt_id}"
        }
        extra_ld_tags += f'\n  <script type="application/ld+json">{json.dumps(v_ld, ensure_ascii=False)}</script>'
        ar = "aspect-ratio:9/16;max-width:340px;margin:12px auto;" if yt_shorts else "aspect-ratio:16/9;margin:12px 0;"
        yt_embed_html = f'<div style="width:100%;{ar}border-radius:14px;overflow:hidden;border:1px solid rgba(212,175,55,.35);"><iframe src="https://www.youtube-nocookie.com/embed/{yt_id}?rel=0" style="width:100%;height:100%;border:0;" allowfullscreen loading="lazy"></iframe></div>'

    bc_mid = f'<a href="{SITE_URL}/bairros/{bairro_slug}.html">{html.escape(bairro)}</a> › ' if bairro_slug else ""
    bairro_btn = f'<a class="btn btn-e" href="{SITE_URL}/bairros/{bairro_slug}.html">📍 Preço/m² em {html.escape(bairro)}</a>' if bairro_slug else ""
    lp_url = item.get("lpUrl") or ""
    lp_btn = f'<a class="btn btn-e" href="{SITE_URL}{lp_url}">🌿 Página Oficial do Empreendimento</a>' if lp_url.startswith("/") else ""
    m3d_url = item.get("mapa3dUrl") or ""
    m3d_href = (SITE_URL + m3d_url) if m3d_url.startswith("/") else m3d_url
    m3d_btn = f'<a class="btn btn-g" href="{html.escape(m3d_href)}">🎮 Ver na Maquete 3D</a>' if m3d_href else ""

    pm2_box = f'<div class="kpi"><small>Valor / m² da Unidade</small><strong>{html.escape(item["pm2Note"])}</strong></div>' if item.get("pm2Note") else ""
    pos_box = f'<div class="kpi"><small>Posição &amp; Perfil</small><strong>{html.escape(item["posFacts"][0])}</strong></div>' if item.get("posFacts") else ""
    kpi_html = f'<div class="kpi-row">{pm2_box}{pos_box}</div>' if (pm2_box or pos_box) else ""

    faq_html = ""
    if faqs:
        faq_items = "".join(f'<h3>{html.escape(q)}</h3><p>{html.escape(a)}</p>' for q, a in faqs)
        faq_html = f'<section class="card faq"><h2>Perguntas Frequentes sobre esta Unidade</h2>{faq_items}</section>'

    neighbors = item.get("neighbors") or []
    rel_html = ""
    if neighbors:
        rel_cards = "".join(
            f'<a class="rel-item" href="{SITE_URL}/imovel/{ns}/"><strong>{html.escape(nt)}</strong><span>{html.escape(nd)}</span></a>'
            for ns, nt, nd in neighbors[:4]
        )
        rel_html = f'<section class="card"><h2>Unidades Próximas e Alternativas no {html.escape(bairro)}</h2><div class="rel-list">{rel_cards}</div></section>'

    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head>
  <meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{html.escape(page_url)}">
{FAVICON_HEAD}
  <meta property="og:type" content="website"><meta property="og:site_name" content="GUILD IMOB">
  <meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{html.escape(page_url)}"><meta property="og:image" content="{html.escape(img)}">
  <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>{extra_ld_tags}
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-BTB03PK7LE"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-BTB03PK7LE');</script>
  <style>{BASE_SEO_CSS}</style>
</head><body>
{_seo_header()}
<main>
  <div class="bc"><a href="{SITE_URL}/">GUILD IMOB</a> › {bc_mid}{html.escape(h1[:56])}</div>
  <article class="card">
    <h1>{html.escape(h1)}</h1>
    <div style="font-size:.86rem;color:#cbd5e1;">📍 {html.escape(bairro)} — {html.escape(cidade)}</div>
    {f'<div class="price">{html.escape(val_str)}</div>' if val_str else ''}
    {f'<img class="hero-img" src="{html.escape(img)}" alt="{html.escape(h1)}" loading="eager">' if img and not img.endswith('favicon.png') else ''}
    <div class="pills">{''.join(f'<span class="pill">{html.escape(p)}</span>' for p in pills)}</div>
    {kpi_html}
    {yt_embed_html}
    <p style="font-size:.9rem;color:#e2e8f0;white-space:pre-line;">{html.escape(body_desc[:1800])}</p>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:16px;">
      <a class="btn btn-g" href="{html.escape(target_url)}">🏛️ Abrir Galeria Completa e Simulador →</a>
      {m3d_btn}
      {lp_btn}
      {bairro_btn}
    </div>
  </article>
  {faq_html}
  {rel_html}
</main>
{_seo_footer()}
</body></html>"""

def render_bairro_page(b_obj, b_slug, props_here, neighbor_links):
    nome = _title_pt(b_obj.get("nome") or b_slug.replace("-", " "))
    cidade = str(b_obj.get("cidade") or "Bauru - SP").strip()
    cid_short = cidade.split("-")[0].strip() or "Bauru"
    amostras = int(b_obj.get("amostras") or 0)
    casa_m2 = float(b_obj.get("casaProntaM2") or b_obj.get("casaM2") or 0)
    alto_m2 = float(b_obj.get("casaCompletaM2") or 0)
    apto_m2 = float(b_obj.get("aptoM2") or 0)
    terr_m2 = float(b_obj.get("terrenoInteiroM2") or b_obj.get("terrenoM2") or 0)

    page_url = f"{SITE_URL}/bairros/{b_slug}.html"
    title = f"Casas e Imóveis à Venda em {nome}, {cid_short} | Preço m² — GUILD IMOB"[:68]
    desc = f"Veja casas, terrenos e o preço real do metro quadrado em {nome} ({cid_short}). " + (f"Mediana de casas: {brl(casa_m2)}/m². " if casa_m2 > 0 else "") + "Avaliação grátis GUILD IMOB."

    nk = _norm_txt(nome)
    lazer = []
    for k, arr in CONDO_LAZER_SEO.items():
        if k in nk:
            lazer = arr
            break

    kpis = []
    if casa_m2 > 0: kpis.append(("Casa Pronta / m²", f"{brl(casa_m2)}/m²"))
    if alto_m2 > 0: kpis.append(("Alto Padrão / m²", f"{brl(alto_m2)}/m²"))
    if apto_m2 > 0: kpis.append(("Apartamento / m²", f"{brl(apto_m2)}/m²"))
    if terr_m2 > 0: kpis.append(("Terreno / m²", f"{brl(terr_m2)}/m²"))

    faq_ld = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": f"Quanto custa o metro quadrado em {nome}, {cid_short}?",
             "acceptedAnswer": {"@type": "Answer", "text": f"Com base em {amostras} amostras monitoradas pela GUILD IMOB em {nome}, a mediana de referência é " + (f"{brl(casa_m2)}/m² para casas" if casa_m2 > 0 else "atualizada semanalmente no Radar de Mercado") + (f" e {brl(terr_m2)}/m² para terrenos." if terr_m2 > 0 else ".")}},
            {"@type": "Question", "name": f"Como avaliar ou anunciar meu imóvel em {nome}?",
             "acceptedAnswer": {"@type": "Answer", "text": f"Use o Avaliador Gratuito da GUILD IMOB ou cadastre seu imóvel gratuitamente em guildimob.com/#anunciar."}}
        ]
    }
    cards_html = ""
    if props_here:
        rows = []
        for p, ps in props_here[:12]:
            pt = clean_mojibake(p.get("titulo") or make_seo_title(p))
            pv = brl(p.get("valor") or p.get("valorAVista") or 0)
            p_img = str(p.get("cover") or "")
            rows.append(f'<a class="mini" href="{SITE_URL}/imovel/{ps}/">{f"<img src={json.dumps(p_img)} alt={json.dumps(pt)} loading=lazy>" if p_img and not p_img.startswith("data:") else ""}<strong>{html.escape(pt)}</strong><span style="color:#34D399;font-weight:800;">{html.escape(pv or "Consulte")}</span></a>')
        cards_html = f'<section class="card"><h2>🏡 Imóveis e Lotes em {html.escape(nome)}</h2><div class="grid">{"".join(rows)}</div></section>'
    else:
        cards_html = f'<section class="card"><h2>🏡 Procurando ou Vendendo em {html.escape(nome)}?</h2><p style="font-size:.88rem;color:#cbd5e1;">Veja o catálogo completo ao vivo ou cadastre seu imóvel em {html.escape(nome)} gratuitamente para avaliação presencial e Match de Permuta.</p><div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px;"><a class="btn btn-g" href="{SITE_URL}/">🔍 Ver Catálogo Completo</a><a class="btn btn-e" href="{SITE_URL}/#anunciar">🏛️ Cadastrar Imóvel em {html.escape(nome)}</a></div></section>'

    lazer_html = f'<div class="pills">{"".join(f"<span class=pill>✨ {html.escape(x)}</span>" for x in lazer)}</div>' if lazer else ""
    nb_html = "".join(f'<a class="nb" href="{SITE_URL}/bairros/{ns}.html">{html.escape(nn)}</a>' for nn, ns in neighbor_links[:10])

    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head>
  <meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc[:160])}">
  <link rel="canonical" href="{html.escape(page_url)}">
{FAVICON_HEAD}
  <meta property="og:type" content="website"><meta property="og:site_name" content="GUILD IMOB">
  <meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc[:160])}">
  <meta property="og:url" content="{html.escape(page_url)}"><meta property="og:image" content="{SITE_URL}/favicon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
  <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-BTB03PK7LE"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-BTB03PK7LE');</script>
  <style>{BASE_SEO_CSS}</style>
</head><body>
{_seo_header()}
<main>
  <div class="bc"><a href="{SITE_URL}/">GUILD IMOB</a> › <a href="{SITE_URL}/preco-metro-quadrado-bauru.html">Bairros e Condomínios</a> › {html.escape(nome)}</div>
  <section class="card">
    <h1>Casas e Imóveis à Venda em {html.escape(nome)} — {html.escape(cid_short)}/SP</h1>
    <p style="font-size:.88rem;color:#cbd5e1;">Raio-X do mercado imobiliário em <strong>{html.escape(nome)}</strong> com base em <strong>{amostras} amostras reais</strong> monitoradas pela GUILD IMOB.</p>
    {f'<div class="kpi-row">{"".join(f"<div class=kpi><small>{k}</small><strong>{v}</strong></div>" for k,v in kpis)}</div>' if kpis else ''}
    {lazer_html}
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px;">
      <a class="btn btn-g" href="{SITE_URL}/quanto-vale-meu-imovel-bauru.html">💰 Avaliar Meu Imóvel em {html.escape(nome)}</a>
      <a class="btn btn-e" href="{SITE_URL}/construir-ou-comprar-bauru.html">🏗️ Simular Construção vs. Pronta</a>
    </div>
  </section>
  {cards_html}
  <section class="card faq">
    <h2>📌 Perguntas Frequentes sobre {html.escape(nome)}</h2>
    <h3>Quanto custa o metro quadrado em {html.escape(nome)}?</h3>
    <p>Pelo monitoramento regional da GUILD IMOB ({amostras} amostras ativas), {f"casas prontas têm mediana de {brl(casa_m2)}/m²" if casa_m2 > 0 else "os valores variam conforme padrão"}{f" e terrenos em torno de {brl(terr_m2)}/m²" if terr_m2 > 0 else ""}.</p>
    <h3>Como anunciar ou permutar em {html.escape(nome)}?</h3>
    <p>Cadastre gratuitamente em guildimob.com/#anunciar para avaliação presencial, vídeo 9:16 e cruzamento de permutas.</p>
  </section>
  <section class="card">
    <h2>🗺️ Outros Bairros e Condomínios em Bauru e Piratininga</h2>
    <div class="pills">{nb_html}</div>
  </section>
</main>
{_seo_footer()}
</body></html>"""

def render_category_hub_page(hub, matched_items, all_hubs, today):
    slug = hub["slug"]
    page_url = f"{SITE_URL}/{slug}/"
    title = hub["title"]
    desc = hub["desc"][:160]
    h1 = hub["h1"]
    intro = hub["intro"]

    list_elements = []
    cards = []
    if hub.get("is_launches"):
        for idx, lk in enumerate(CONDO_META.keys(), 1):
            m = CONDO_META[lk]
            lp = m.get("lp") or "/"
            lp_full = lp if lp.startswith("http") else f"{SITE_URL}{lp}"
            m3d = m.get("mapa3d") or ""
            m3d_full = m3d if m3d.startswith("http") else (f"{SITE_URL}{m3d}" if m3d else "")
            cnt = sum(1 for _, it, _, _ in matched_items if _norm_txt(m["nome"].split("—")[0]) in _norm_txt(str(it.get("bairro") or "")))
            badge = f"{cnt} unidades/lotes" if cnt > 0 else m.get("regiao", "Bauru / Região")
            cards.append(
                f'<div class="mini" style="display:flex;flex-direction:column;justify-content:space-between;gap:6px;">'
                f'<div><strong style="display:block;margin-bottom:4px;">{html.escape(m["nome"])}</strong>'
                f'<span style="font-size:.78rem;color:#94a3b8;display:block;">{html.escape(m.get("cidade","Bauru - SP"))} • {html.escape(badge)}</span>'
                f'<p style="font-size:.78rem;color:#cbd5e1;margin:6px 0 0;line-height:1.4;">{html.escape(m.get("desc","")[:135])}...</p></div>'
                f'<div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px;">'
                f'<a class="btn btn-g" style="padding:6px 10px;font-size:.74rem;" href="{html.escape(lp_full)}">Ver Página Oficial</a>'
                + (f'<a class="btn btn-e" style="padding:6px 10px;font-size:.74rem;" href="{html.escape(m3d_full)}">Mapa 3D</a>' if m3d_full and m3d_full != lp_full else '')
                + f'</div></div>'
            )
            list_elements.append({"@type": "ListItem", "position": idx, "name": m["nome"], "url": lp_full})
    else:
        for idx, (islug, it, _, _) in enumerate(matched_items[:36], 1):
            it_title = clean_mojibake(it.get("titulo") or make_seo_title(it))
            hide_p = bool(it.get("hidePrice"))
            val = 0 if hide_p else float(it.get("valor") or it.get("valorAVista") or 0)
            price_str = "Sob Consulta (Private)" if hide_p else (brl(val) if val > 0 else "Consulte")
            bairro_str = clean_mojibake(str(it.get("bairro") or "Bauru - SP"))
            area = float(it.get("area") or it.get("areaTotal") or 0)
            area_str = f" • {area:g} m²" if area > 0 else ""
            p_img = str(it.get("cover") or "")
            u_url = f"{SITE_URL}/imovel/{islug}/"
            cards.append(
                f'<a class="mini" href="{u_url}">'
                + (f'<img src={json.dumps(p_img)} alt={json.dumps(it_title)} loading="lazy">' if p_img and not p_img.startswith("data:") else '')
                + f'<strong>{html.escape(it_title)}</strong>'
                + f'<span style="font-size:.76rem;color:#94a3b8;display:block;margin:2px 0;">{html.escape(bairro_str)}{html.escape(area_str)}</span>'
                + f'<span style="color:#34D399;font-weight:800;">{html.escape(price_str)}</span></a>'
            )
            list_elements.append({"@type": "ListItem", "position": idx, "name": it_title, "url": u_url})

    grid_block = (
        f'<section class="card"><h2>📌 Opções Selecionadas ({len(matched_items) if not hub.get("is_launches") else len(CONDO_META)} disponíveis)</h2><div class="grid">{"".join(cards)}</div></section>'
        if cards else
        f'<section class="card"><h2>📌 Catálogo Atualizado Ao Vivo</h2><p style="font-size:.88rem;color:#cbd5e1;">Confira todas as unidades atualizadas em tempo real no catálogo oficial da GUILD IMOB.</p><a class="btn btn-g" href="{SITE_URL}/">🔍 Abrir Catálogo Completo</a></section>'
    )

    ld_collection = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": h1,
        "description": desc,
        "url": page_url,
        "mainEntity": {"@type": "ItemList", "itemListElement": list_elements[:20]}
    }
    other_links = "".join(
        f'<a class="nb" href="{SITE_URL}/{h["slug"]}/">{html.escape(h["short"])}</a>'
        for h in all_hubs if h["slug"] != slug
    )

    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head>
  <meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{html.escape(page_url)}">
{FAVICON_HEAD}
  <meta property="og:type" content="website"><meta property="og:site_name" content="GUILD IMOB">
  <meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{html.escape(page_url)}"><meta property="og:image" content="{SITE_URL}/favicon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
  <script type="application/ld+json">{json.dumps(ld_collection, ensure_ascii=False)}</script>
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-BTB03PK7LE"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-BTB03PK7LE');</script>
  <style>{BASE_SEO_CSS}</style>
</head><body>
{_seo_header()}
<main>
  <div class="bc"><a href="{SITE_URL}/">GUILD IMOB</a> › {html.escape(hub["short"])}</div>
  <section class="card">
    <h1>{html.escape(h1)}</h1>
    <p style="font-size:.9rem;color:#cbd5e1;">{html.escape(intro)}</p>
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px;">
      <a class="btn btn-g" href="{SITE_URL}/">🏛️ Abrir Vitrine Interativa</a>
      <a class="btn btn-e" href="{SITE_URL}/quanto-vale-meu-imovel-bauru.html">💰 Avaliar Imóvel</a>
      <a class="btn btn-e" href="{SITE_URL}/simulador-permuta-bauru.html">🔄 Simulador de Permuta</a>
    </div>
  </section>
  {grid_block}
  <section class="card">
    <h2>🧭 Outras Categorias em Bauru e Piratininga</h2>
    <div class="pills">{other_links}</div>
  </section>
</main>
{_seo_footer()}
</body></html>"""

CATEGORY_HUBS = [
    {
        "slug": "lancamentos-imobiliarios-bauru",
        "short": "Lançamentos em Bauru",
        "title": "Lançamentos Imobiliários em Bauru e Piratininga | GUILD IMOB",
        "h1": "Lançamentos Imobiliários em Bauru e Região (2026)",
        "desc": "Explore os principais lançamentos em Bauru e Piratininga: Harmonis, City Towers Two, City Mall, Terracota, Guestier, Villa Dumont e mais.",
        "intro": "Curadoria oficial dos principais condomínios fechados, apartamentos de alto padrão e centros comerciais em Bauru e Piratininga com atendimento Private e mapas 3D interativos.",
        "is_launches": True,
    },
    {
        "slug": "apartamentos-a-venda-bauru",
        "short": "Apartamentos em Bauru",
        "title": "Apartamentos à Venda em Bauru - SP | GUILD IMOB",
        "h1": "Apartamentos à Venda em Bauru - SP",
        "desc": "Apartamentos à venda em Bauru na Zona Sul, Vila Aviação, Jardim Estoril e frente à UNESP. Plantas de 1 a 4 suítes com financiamento facilitado.",
        "intro": "Seleção atualizada de apartamentos prontos e na planta em Bauru com plantas detalhadas, simulação de financiamento e atendimento direto.",
        "filter": lambda it: "apartamento" in _norm_txt(str(it.get("tipo") or it.get("titulo") or "")) or "studio" in _norm_txt(str(it.get("titulo") or "")) or "duplex" in _norm_txt(str(it.get("titulo") or "")) and "casa" not in _norm_txt(str(it.get("titulo") or "")),
    },
    {
        "slug": "apartamento-alto-padrao-bauru",
        "short": "Alto Padrão Bauru",
        "title": "Apartamentos de Alto Padrão em Bauru - SP | GUILD IMOB",
        "h1": "Apartamentos de Alto Padrão à Venda em Bauru",
        "desc": "Apartamentos de alto padrão e coberturas em Bauru: City Towers Two, Lafite, New Valley e mais na Zona Sul e Vila Aviação.",
        "intro": "Unidades exclusivas de alto padrão em Bauru com lazer completo, varanda gourmet, múltiplas suítes e curadoria Private GUILD IMOB.",
        "filter": lambda it: ("apartamento" in _norm_txt(str(it.get("tipo") or it.get("titulo") or "")) or "cobertura" in _norm_txt(str(it.get("titulo") or ""))) and (bool(it.get("hidePrice")) or float(it.get("valor") or 0) >= 650000 or "city towers" in _norm_txt(str(it.get("bairro") or "")) or "lafite" in _norm_txt(str(it.get("bairro") or ""))),
    },
    {
        "slug": "casas-a-venda-bauru",
        "short": "Casas em Bauru",
        "title": "Casas e Sobrados à Venda em Bauru e Condomínios | GUILD IMOB",
        "h1": "Casas e Sobrados à Venda em Bauru e Região",
        "desc": "Casas térreas, sobrados e casas duplex em condomínio fechado e bairros nobres de Bauru e Piratininga com avaliação e permuta.",
        "intro": "Casas selecionadas em Bauru e condomínios da região com documentação verificada, opção de permuta e simulação de financiamento.",
        "filter": lambda it: "casa" in _norm_txt(str(it.get("tipo") or it.get("titulo") or "")) or "sobrado" in _norm_txt(str(it.get("tipo") or it.get("titulo") or "")),
    },
    {
        "slug": "terrenos-em-condominio-bauru",
        "short": "Terrenos em Condomínio",
        "title": "Terrenos em Condomínio Fechado em Bauru - SP | GUILD IMOB",
        "h1": "Terrenos e Lotes em Condomínio Fechado em Bauru",
        "desc": "Lotes e terrenos em condomínio fechado em Bauru: Harmonis, Terracota, Villa Dumont e mais com mapas 3D interativos.",
        "intro": "Lotes residenciais em condomínios fechados de Bauru e região com tabela atualizada, fluxo parcelado direto e implantação 3D.",
        "filter": lambda it: ("terreno" in _norm_txt(str(it.get("tipo") or it.get("titulo") or "")) or "lote" in _norm_txt(str(it.get("tipo") or it.get("titulo") or ""))) and "piratininga" not in _norm_txt(str(it.get("cidade") or "")),
    },
    {
        "slug": "terrenos-a-venda-piratininga",
        "short": "Terrenos Piratininga",
        "title": "Terrenos à Venda em Piratininga - SP (Condomínios) | GUILD IMOB",
        "h1": "Terrenos e Lotes à Venda em Piratininga - SP",
        "desc": "Terrenos em condomínio fechado em Piratininga - SP: Destino Guestier, Villa de León I e II a 7 minutos da Zona Sul de Bauru.",
        "intro": "Lotes e casas em condomínios fechados em Piratininga no eixo da Zona Sul de Bauru, com clube completo e segurança 24h.",
        "filter": lambda it: "piratininga" in _norm_txt(str(it.get("cidade") or "") + " " + str(it.get("bairro") or "")),
    },
    {
        "slug": "lojas-para-alugar-bauru",
        "short": "Lojas para Alugar",
        "title": "Lojas e Salas Comerciais para Alugar ou Comprar em Bauru | GUILD IMOB",
        "h1": "Lojas e Pontos Comerciais em Bauru - SP",
        "desc": "Lojas comerciais e salas corporativas em Bauru: City Mall (antigo Clube Luso) e New Valley Office na Zona Sul.",
        "intro": "Pontos comerciais estratégicos e salas corporativas em Bauru para operação própria ou investimento com alto fluxo na Zona Sul.",
        "filter": lambda it: any(w in _norm_txt(str(it.get("tipo") or "") + " " + str(it.get("titulo") or "") + " " + str(it.get("bairro") or "")) for w in ("comercial", "loja", "sala", "mall", "locacao")),
    },
    {
        "slug": "imoveis-permuta-bauru",
        "short": "Imóveis com Permuta",
        "title": "Imóveis que Aceitam Permuta e Veículo em Bauru | GUILD IMOB",
        "h1": "Imóveis com Estudo de Permuta e Carro na Entrada em Bauru",
        "desc": "Encontre imóveis em Bauru que estudam permuta por casa, apartamento, terreno ou veículo pela Tabela FIPE.",
        "intro": "Oportunidades selecionadas em Bauru e Piratininga com flexibilidade de negociação, uso de veículo FIPE e simulador de permuta.",
        "filter": lambda it: "permuta" in _norm_txt(str(it.get("descricao") or "") + " " + str(it.get("titulo") or "")) or float(it.get("valor") or 0) > 0,
    },
]

def main(offline_test=False):
    if offline_test:
        payload = {"ok": True, "imoveis": [], "lancamentosLive": {}, "mercadoRegional": {"bairros": {}}}
    else:
        req = urllib.request.Request(f"{API_URL}?action=getImoveis", headers={"User-Agent": "GUILD-IMOB-SEO-V3.7"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        if not payload.get("ok"):
            raise RuntimeError("API getImoveis retornou erro")

    today = datetime.now(timezone(timedelta(hours=-3))).strftime("%Y-%m-%d")
    items = []
    seen = set()
    by_bairro = {}

    # 1. Imóveis ativos de proprietários
    for p in (payload.get("imoveis") or []):
        if str(p.get("status") or "ATIVO").upper() != "ATIVO":
            continue
        slug = safe_slug(p.get("slug") or p.get("codigo") or p.get("id"))
        if not slug or slug in seen:
            continue
        seen.add(slug)
        midias = p.get("midias") or []
        cover = ""
        yt_id = ""
        yt_shorts = False
        has_360 = False
        if isinstance(midias, list):
            for m0 in midias:
                if not isinstance(m0, dict): continue
                mt = m0.get("type")
                mn = str(m0.get("name") or "")
                if mt == "youtube" and m0.get("videoId"):
                    yt_id = str(m0.get("videoId"))
                    yt_shorts = bool(m0.get("isShorts"))
                elif mt == "tour360_meta" and m0.get("scenes"):
                    has_360 = True
                elif not cover and mt != "video" and not mn.startswith("TOUR360__"):
                    cover = m0.get("full") or m0.get("thumb") or ""
        p["cover"] = cover
        p["youtubeId"] = yt_id
        p["youtubeShorts"] = yt_shorts
        p["hasTour360"] = has_360
        items.append((slug, p, (p.get("atualizadoEm") or p.get("criadoEm") or today)[:10], "0.90"))
        b_key = _norm_txt(str(p.get("bairro") or "").split("—")[0].strip())
        if b_key: by_bairro.setdefault(b_key, []).append((p, slug))

    # 2. TODOS os lançamentos (atuais e futuros) com Motor Anti-Duplicação V3.7 automático!
    live = payload.get("lancamentosLive") or {}
    idx_lots_map = load_launch_lots_from_index_html()
    for ik, ilots in idx_lots_map.items():
        DEFAULT_LAUNCH_LOTS[ik] = ilots
    all_keys = list(dict.fromkeys(list(DEFAULT_LAUNCH_LOTS.keys()) + list(live.keys())))
    for k in all_keys:
        entry = live.get(k) or {}
        lots = entry.get("activeLots") if isinstance(entry.get("activeLots"), list) and entry.get("activeLots") else DEFAULT_LAUNCH_LOTS.get(k, [])
        if not lots:
            continue
        meta = auto_meta_for_launch(k, lots)

        # Precompute cohort stats (avg price/m2 overall and per quadra/tower + unit index for neighbor cross-linking)
        pm2_all = []
        pm2_by_q = {}
        count_q = {}
        unit_refs = []
        for lot in lots:
            q = str(lot.get("q") or "").strip().upper()
            l_raw = str(lot.get("l") or "").strip()
            l_num_str = re.sub(r"\D", "", l_raw)
            l_pad = l_num_str.zfill(2) if l_num_str else l_raw
            if not q or not l_pad:
                continue
            u_slug = safe_slug(f"{k}-q{q}-l{l_pad}")
            a = float(lot.get("m") or 0)
            v = float(lot.get("v") or 0)
            if a > 0 and v > 0:
                pm2_all.append(v / a)
                pm2_by_q.setdefault(q, []).append(v / a)
            count_q[q] = count_q.get(q, 0) + 1
            unit_refs.append((u_slug, q, l_pad, a, v, lot))

        cohort_stats = {
            "avg_pm2": (sum(pm2_all) / len(pm2_all)) if pm2_all else 0,
            "by_q": {qk: sum(vs)/len(vs) for qk, vs in pm2_by_q.items() if vs},
            "count_q": count_q
        }

        for idx_u, (u_slug, q, l_pad, a, v, lot) in enumerate(unit_refs):
            if u_slug in seen:
                continue
            seen.add(u_slug)
            # Pick up to 3 smart neighbor links (next unit, previous unit, and a different area/price option)
            nbrs = []
            cand_indices = [(idx_u + 1) % len(unit_refs), (idx_u - 1) % len(unit_refs), (idx_u + max(2, len(unit_refs)//3)) % len(unit_refs)]
            used_s = {u_slug}
            for ci in cand_indices:
                ns, nq, nl, na, nv, _ = unit_refs[ci]
                if ns not in used_s:
                    used_s.add(ns)
                    lbl = f"Quadra {nq} • Lote {nl}" if meta["categoria"] in ("CONDOMINIO_FECHADO", "LOTEAMENTO_FECHADO") else f"Unidade {nq}-{nl}"
                    sub = f"{na:g} m²" + (f" • {brl(nv)}" if nv > 0 else "")
                    nbrs.append((ns, lbl, sub))
            item = build_unique_launch_item(k, meta, lot, idx_u, cohort_stats, nbrs)
            items.append((u_slug, item, today, "0.82"))
            b_key = _norm_txt(meta["nome"].split("—")[0].strip())
            if b_key: by_bairro.setdefault(b_key, []).append((item, u_slug))

    # 3. Mapeia bairros/condomínios reais do Radar (81 imobiliárias)
    mkt = payload.get("mercadoRegional") or {}
    bairros_map = mkt.get("bairros") or {}
    valid_bairros = []
    bairro_slug_lookup = {}
    for bk, b in bairros_map.items():
        if not isinstance(b, dict) or int(b.get("amostras") or 0) <= 0:
            continue
        nome = _title_pt(b.get("nome") or bk)
        cid = str(b.get("cidade") or "Bauru").split("-")[0].strip() or "Bauru"
        b_slug = safe_slug(f"{_norm_txt(nome)}-{_norm_txt(cid)}")
        valid_bairros.append((nome, b_slug, b))
        bairro_slug_lookup[_norm_txt(nome)] = b_slug

    # Recria pastas /imovel/ e /bairros/ limpas
    for folder in ("imovel", "bairros"):
        if os.path.exists(folder):
            shutil.rmtree(folder)
        os.makedirs(folder, exist_ok=True)

    xml_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        f'  <url><loc>{SITE_URL}/</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>'
    ]
    SKIP_ROOT = {"index.html", "anunciar-imovel-bauru.html", "preco-m2-bauru.html", "simulador-financiamento-bauru.html", "dossie-contestacao-condominios.html", "dossie-contestacao-bairros.html", "auditoria-guildimob.html", "arquitetura-evolucao-guildimob.html"}
    LAUNCH_PAGES = {"harmonis-bauru.html", "guestier-3-bauru.html", "mercadao-gourmet-bauru.html", "guestier-duplex-bauru.html", "new-valley-bild-bauru.html", "terracota-bauru.html", "vitta-azure-bauru.html", "lafite-bauru.html", "bllis-bauru.html", "unic-bauru.html", "villa-dumont-bauru.html", "villa-de-leon-bauru.html", "villa-de-leon-2-bauru.html", "city-towers-bauru.html", "city-towers-two-bauru.html", "city-mall-bauru.html", "horizon-bauru.html"}
    for root_fn in sorted(os.listdir(".")):
        low = root_fn.lower()
        if low.endswith(".html") and low not in SKIP_ROOT and not low.startswith(("copiar_", "preview_", "google")):
            prio_root = "0.96" if low in LAUNCH_PAGES else "0.92"
            xml_lines.append(f'  <url><loc>{SITE_URL}/{root_fn}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>{prio_root}</priority></url>')

    # Gera páginas individuais de imóveis e lotes (SEM cloaking/redirecionamento!)
    for slug, item, lastmod, prio in items:
        d = os.path.join("imovel", slug)
        os.makedirs(d, exist_ok=True)
        b_norm = _norm_txt(str(item.get("bairro") or "").split("—")[0].strip())
        bs = bairro_slug_lookup.get(b_norm, "")
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_static_html(item, slug, bs))
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", lastmod):
            lastmod = today
        xml_lines.append(f'  <url><loc>{SITE_URL}/imovel/{slug}/</loc><lastmod>{lastmod}</lastmod><changefreq>weekly</changefreq><priority>{prio}</priority></url>')

    # Gera páginas-hub de TODOS os Bairros & Condomínios
    valid_bairros.sort(key=lambda x: int(x[2].get("amostras") or 0), reverse=True)
    top_links = [(n, s) for n, s, _ in valid_bairros[:12]]
    for nome, b_slug, b_obj in valid_bairros:
        props_here = by_bairro.get(_norm_txt(nome), [])
        neighbors = [(n, s) for n, s in top_links if s != b_slug][:10]
        with open(os.path.join("bairros", f"{b_slug}.html"), "w", encoding="utf-8") as f:
            f.write(render_bairro_page(b_obj, b_slug, props_here, neighbors))
        xml_lines.append(f'  <url><loc>{SITE_URL}/bairros/{b_slug}.html</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>0.88</priority></url>')

    # Gera páginas-hub estáticas de Categorias e Lançamentos em Bauru/Piratininga
    for hub in CATEGORY_HUBS:
        hslug = hub["slug"]
        if os.path.exists(hslug):
            shutil.rmtree(hslug)
        os.makedirs(hslug, exist_ok=True)
        if hub.get("is_launches"):
            matched = items
        else:
            flt = hub["filter"]
            matched = [tup for tup in items if flt(tup[1])]
        with open(os.path.join(hslug, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_category_hub_page(hub, matched, CATEGORY_HUBS, today))
        xml_lines.append(f'  <url><loc>{SITE_URL}/{hslug}/</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>0.90</priority></url>')

    xml_lines.append("</urlset>")
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write("\n".join(xml_lines) + "\n")

    print(f"SUCCESS V4.2: {len(items)} imóveis/lotes (Anti-Duplicação 5 camadas) + {len(valid_bairros)} bairros + {len(CATEGORY_HUBS)} hubs de categoria + sitemap.xml ({len(xml_lines)-3} URLs) gerados!")

if __name__ == "__main__":
    import sys
    main(offline_test=("--offline-test" in sys.argv))
