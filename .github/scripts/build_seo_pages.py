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

CONDO_META = {
    "harmonis": {"nome": "Harmonis Parque Residencial", "cidade": "Bauru - SP", "desc": "Condominio fechado de alto padrao em Bauru com 5 clubes, parque urbano, lago e seguranca 24h."},
    "guestier3": {"nome": "Guestier Residencial Boutique III", "cidade": "Piratininga - SP", "desc": "Condominio boutique com lazer estilo resort, praia artificial, piscina borda infinita e portaria 24h."}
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
    # Evita "no Em Condomínio" escolhendo o nome real do bairro/condomínio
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

def render_static_html(item, slug):
    title = make_seo_title(item)
    desc = make_seo_desc(item)
    page_url = f"{SITE_URL}/imovel/{slug}/"
    target_url = f"{SITE_URL}/?imovel={urllib.parse.quote(slug)}"
    img = item.get("cover") or f"{SITE_URL}/favicon.png"
    val_num = float(item.get("valor") or 0)
    val_str = brl(val_num)
    h1 = clean_mojibake(item.get("titulo") or title)
    bairro = clean_mojibake(item.get("bairro") or "")
    cidade = clean_mojibake(item.get("cidade") or "Bauru - SP")
    body_desc = clean_mojibake(item.get("descricao") or desc)

    ld = {
        "@context": "https://schema.org",
        "@type": "RealEstateListing",
        "name": h1,
        "description": desc,
        "url": page_url,
        "image": img,
        "offers": {
            "@type": "Offer",
            "price": val_num,
            "priceCurrency": "BRL",
            "availability": "https://schema.org/InStock"
        } if val_num > 0 else None,
        "address": {
            "@type": "PostalAddress",
            "addressLocality": cidade,
            "addressRegion": "SP",
            "addressCountry": "BR"
        }
    }
    if ld["offers"] is None:
        del ld["offers"]

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{html.escape(page_url)}">
  <link rel="icon" type="image/png" href="{SITE_URL}/favicon.png">
  <link rel="shortcut icon" href="{SITE_URL}/favicon.ico">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="GUILD IMOB — Imobiliária em Bauru">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{html.escape(page_url)}">
  <meta property="og:image" content="{html.escape(img)}">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
  <script>
    // Redireciona visitantes humanos direto para a vitrine interativa Liquid Glass
    if (!/bot|googlebot|crawler|spider|bingbot|whatsapp|facebookexternalhit|twitterbot|slurp/i.test(navigator.userAgent || "")) {{
      window.location.replace({json.dumps(target_url)});
    }}
  </script>
  <style>
    body{{margin:0;padding:24px;font-family:system-ui,-apple-system,sans-serif;background:#060d1a;color:#f8fafc;line-height:1.5}}
    .card{{max-width:720px;margin:0 auto;background:#0c172c;border:1px solid rgba(212,175,55,.35);border-radius:16px;padding:22px}}
    h1{{color:#f3e5ab;margin-top:0;font-size:1.4rem}}
    .price{{color:#34d399;font-size:1.25rem;font-weight:800;margin:8px 0}}
    a.btn{{display:inline-block;margin-top:14px;padding:12px 20px;border-radius:999px;background:#d4af37;color:#060d1a;font-weight:800;text-decoration:none}}
  </style>
<script async data-cfasync="false" src="https://www.googletagmanager.com/gtag/js?id=G-BTB03PK7LE"></script><script data-cfasync="false">window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-BTB03PK7LE");</script>
</head>
<body>
  <main class="card">
    <h1>{html.escape(h1)}</h1>
    {f'<div class="price">{html.escape(val_str)}</div>' if val_str else ''}
    <p><strong>Localização:</strong> {html.escape(bairro)} — {html.escape(cidade)}</p>
    <p>{html.escape(body_desc[:600])}</p>
    <a class="btn" href="{html.escape(target_url)}">Abrir Imóvel Completo na GUILD IMOB →</a>
  </main>
  <nav style="margin-top:18px;font-size:13px;color:#64748b;">
    <a href="https://guildimob.com/">Catálogo GUILD IMOB</a> •
    <a href="https://guildimob.com/quanto-vale-meu-imovel-bauru.html">Quanto Vale Meu Imóvel em Bauru? (Avaliador Grátis)</a> •
    <a href="https://guildimob.com/anunciar-imovel-gratis-bauru.html">Anunciar Imóvel Grátis em Bauru</a> •
    <a href="https://guildimob.com/permuta-imoveis-bauru.html">Permuta de Imóveis em Bauru e Piratininga</a>
  </nav>
</body>
</html>
"""

def main():
    req = urllib.request.Request(f"{API_URL}?action=getImoveis", headers={"User-Agent": "GUILD-IMOB-SEO-Bot/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    if not payload.get("ok"):
        raise RuntimeError("API getImoveis retornou erro")

    today = datetime.now(timezone(timedelta(hours=-3))).strftime("%Y-%m-%d")
    items = []
    seen = set()

    # 1. Imoveis ativos de proprietarios
    for p in (payload.get("imoveis") or []):
        if str(p.get("status") or "ATIVO").upper() != "ATIVO":
            continue
        slug = safe_slug(p.get("slug") or p.get("codigo") or p.get("id"))
        if not slug or slug in seen:
            continue
        seen.add(slug)
        midias = p.get("midias") or []
        cover = ""
        if isinstance(midias, list) and midias:
            m0 = midias[0]
            if isinstance(m0, dict):
                cover = m0.get("full") or m0.get("thumb") or ""
        p["cover"] = cover
        items.append((slug, p, (p.get("atualizadoEm") or p.get("criadoEm") or today)[:10], "0.90"))

    # 2. Lotes disponiveis dos lancamentos (Drive live ou tabela padrao ativa)
    live = payload.get("lancamentosLive") or {}
    all_keys = list(dict.fromkeys(list(DEFAULT_LAUNCH_LOTS.keys()) + list(live.keys())))
    for k in all_keys:
        entry = live.get(k) or {}
        lots = entry.get("activeLots") if isinstance(entry.get("activeLots"), list) and entry.get("activeLots") else DEFAULT_LAUNCH_LOTS.get(k, [])
        meta = CONDO_META.get(k, {"nome": k.title(), "cidade": "Bauru - SP", "desc": "Loteamento fechado com infraestrutura completa."})
        for lot in lots:
            q = str(lot.get("q") or "").strip().upper()
            l = re.sub(r"\D", "", str(lot.get("l") or "")).zfill(2)
            if not q or not l:
                continue
            slug = safe_slug(f"{k}-q{q}-l{l}")
            if slug in seen:
                continue
            seen.add(slug)
            area = lot.get("m") or 0
            val = lot.get("v") or 0
            va = lot.get("va") or val
            item = {
                "tipo": "Terreno",
                "titulo": f"{meta['nome']} — Quadra {q} Lote {l} ({lot.get('t') or 'Lote'})",
                "seoTitle": f"Lote {q}-{l} ({area}m²) no {meta['nome']} | Guild Imob",
                "bairro": meta["nome"],
                "cidade": meta["cidade"],
                "valor": val,
                "areaTerreno": area,
                "descricao": f"Lote Quadra {q} Lote {l} com {area}m² no {meta['nome']}. Tabela {brl(val)} (à vista {brl(va)}). {meta['desc']}"
            }
            items.append((slug, item, today, "0.80"))

    # Recria pasta /imovel/ limpa
    out_root = "imovel"
    if os.path.exists(out_root):
        shutil.rmtree(out_root)
    os.makedirs(out_root, exist_ok=True)

    xml_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        f'  <url><loc>{SITE_URL}/</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>'
    ]
    # Inclui automaticamente todas as páginas estáticas .html da raiz (ex: harmonis-bauru.html, guestier-3-piratininga.html, etc.)
    for root_fn in sorted(os.listdir(".")):
        if root_fn.endswith(".html") and root_fn.lower() != "index.html" and not root_fn.lower().startswith("copiar_"):
            xml_lines.append(f'  <url><loc>{SITE_URL}/{root_fn}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>0.90</priority></url>')
    for slug, item, lastmod, prio in items:
        d = os.path.join(out_root, slug)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_static_html(item, slug))
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", lastmod):
            lastmod = today
        xml_lines.append(f'  <url><loc>{SITE_URL}/imovel/{slug}/</loc><lastmod>{lastmod}</lastmod><changefreq>weekly</changefreq><priority>{prio}</priority></url>')
    xml_lines.append("</urlset>")

    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write("\n".join(xml_lines) + "\n")

    print(f"SUCCESS: {len(items)} paginas SEO estaticas + sitemap.xml gerados!")

if __name__ == "__main__":
    main()
