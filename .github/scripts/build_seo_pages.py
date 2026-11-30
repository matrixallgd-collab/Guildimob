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
DEFAULT_LAUNCH_LOTS['guestierduplex'] = [{"q":"F1","l":"01","num":1,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":15.2,"y":11.4},{"q":"F1","l":"02","num":2,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":17.12,"y":12.4},{"q":"F1","l":"03","num":3,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":19.04,"y":13.4},{"q":"F1","l":"09","num":9,"fase":1,"entrega":"Jan/2027","m":200.0,"t":"Casa Duplex 200 m² (4 Suítes • 1 Master c/ Closet)","prod":"d200","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1560000,"va":1560000,"e":78000,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 78.000) + 3x R$ 26.000 obra + 36x pró-soluto R$ 5.135.86 + 80% Habite-se (R$ 1.248.000)","status":"ATIVO","mapStatus":"disponivel","x":30.56,"y":19.4},{"q":"F1","l":"13","num":13,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"RESERVADO","mapStatus":"reservado","x":38.23,"y":23.4},{"q":"F1","l":"15","num":15,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":42.07,"y":25.4},{"q":"F1","l":"16","num":16,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":43.99,"y":26.4},{"q":"F1","l":"59","num":59,"fase":1,"entrega":"Jan/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 70.200) + 3x R$ 23.400 obra + 36x pró-soluto R$ 4.622.28 + 80% Habite-se (R$ 1.123.200)","status":"ATIVO","mapStatus":"disponivel","x":37.1,"y":35.5},{"q":"F1","l":"66","num":66,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":23.3,"y":38.6},{"q":"F1","l":"68","num":68,"fase":1,"entrega":"Jan/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 70.200) + 3x R$ 23.400 obra + 36x pró-soluto R$ 4.622.28 + 80% Habite-se (R$ 1.123.200)","status":"ATIVO","mapStatus":"disponivel","x":20.1,"y":28.5},{"q":"F1","l":"71","num":71,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":18.6,"y":21.1},{"q":"F1","l":"72","num":72,"fase":1,"entrega":"Jan/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 1 (Entrega Jan/2027) • Entrada 5% (R$ 62.400) + 3x R$ 20.800 obra + 36x pró-soluto R$ 4.108.69 + 80% Habite-se (R$ 998.400)","status":"ATIVO","mapStatus":"disponivel","x":16.5,"y":20.5},{"q":"F2","l":"18","num":18,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":47.83,"y":28.4},{"q":"F2","l":"19","num":19,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":49.75,"y":29.4},{"q":"F2","l":"20","num":20,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":51.67,"y":30.4},{"q":"F2","l":"21","num":21,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":53.59,"y":31.4},{"q":"F2","l":"22","num":22,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":55.51,"y":32.4},{"q":"F2","l":"23","num":23,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":57.43,"y":33.4},{"q":"F2","l":"24","num":24,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":59.35,"y":34.4},{"q":"F2","l":"50","num":50,"fase":2,"entrega":"Jul/2027","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":49140,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 49.140) + 9x R$ 8.190 obra + 30x pró-soluto R$ 4.724.75 + 75% Habite-se (R$ 737.100)","status":"ATIVO","mapStatus":"disponivel","x":60.35,"y":46.9},{"q":"F2","l":"51","num":51,"fase":2,"entrega":"Jul/2027","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":49140,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 49.140) + 9x R$ 8.190 obra + 30x pró-soluto R$ 4.724.75 + 75% Habite-se (R$ 737.100)","status":"ATIVO","mapStatus":"disponivel","x":58.45,"y":45.7},{"q":"F2","l":"52","num":52,"fase":2,"entrega":"Jul/2027","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":49140,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 49.140) + 9x R$ 8.190 obra + 30x pró-soluto R$ 4.724.75 + 75% Habite-se (R$ 737.100)","status":"ATIVO","mapStatus":"disponivel","x":56.56,"y":44.5},{"q":"F2","l":"53","num":53,"fase":2,"entrega":"Jul/2027","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":49140,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 49.140) + 9x R$ 8.190 obra + 30x pró-soluto R$ 4.724.75 + 75% Habite-se (R$ 737.100)","status":"ATIVO","mapStatus":"disponivel","x":54.67,"y":43.3},{"q":"F2","l":"55","num":55,"fase":2,"entrega":"Jul/2027","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":70200,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 70.200) + 9x R$ 11.700 obra + 30x pró-soluto R$ 6.749.64 + 75% Habite-se (R$ 1.053.000)","status":"ATIVO","mapStatus":"disponivel","x":50.88,"y":40.9},{"q":"F2","l":"57","num":57,"fase":2,"entrega":"Jul/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 62.400) + 9x R$ 10.400 obra + 30x pró-soluto R$ 5.999.68 + 75% Habite-se (R$ 936.000)","status":"ATIVO","mapStatus":"disponivel","x":47.09,"y":38.5},{"q":"F2","l":"58","num":58,"fase":2,"entrega":"Jul/2027","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":62400,"p":"Fase 2 (Entrega Jul/2027) • Entrada 5% (R$ 62.400) + 9x R$ 10.400 obra + 30x pró-soluto R$ 5.999.68 + 75% Habite-se (R$ 936.000)","status":"ATIVO","mapStatus":"disponivel","x":45.2,"y":37.3},{"q":"F3","l":"26","num":26,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":63.19,"y":36.4},{"q":"F3","l":"29","num":29,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":68.94,"y":39.4},{"q":"F3","l":"32","num":32,"fase":3,"entrega":"Jan/2028","m":200.0,"t":"Casa Duplex 200 m² (4 Suítes • 1 Master c/ Closet)","prod":"d200","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1560000,"va":1560000,"e":117000,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 117.000) + 15x R$ 13.000 obra + 24x pró-soluto R$ 7.356.80 + 70% Habite-se (R$ 1.092.000)","status":"ATIVO","mapStatus":"disponivel","x":74.7,"y":42.4},{"q":"F3","l":"34","num":34,"fase":3,"entrega":"Jan/2028","m":200.0,"t":"Casa Duplex 200 m² (4 Suítes • 1 Master c/ Closet)","prod":"d200","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1560000,"va":1560000,"e":117000,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 117.000) + 15x R$ 13.000 obra + 24x pró-soluto R$ 7.356.80 + 70% Habite-se (R$ 1.092.000)","status":"ATIVO","mapStatus":"disponivel","x":78.54,"y":44.4},{"q":"F3","l":"35","num":35,"fase":3,"entrega":"Jan/2028","m":200.0,"t":"Casa Duplex 200 m² (4 Suítes • 1 Master c/ Closet)","prod":"d200","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1560000,"va":1560000,"e":117000,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 117.000) + 15x R$ 13.000 obra + 24x pró-soluto R$ 7.356.80 + 70% Habite-se (R$ 1.092.000)","status":"ATIVO","mapStatus":"disponivel","x":80.46,"y":45.4},{"q":"F3","l":"36","num":36,"fase":3,"entrega":"Jan/2028","m":200.0,"t":"Casa Duplex 200 m² (4 Suítes • 1 Master c/ Closet)","prod":"d200","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1560000,"va":1560000,"e":117000,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 117.000) + 15x R$ 13.000 obra + 24x pró-soluto R$ 7.356.80 + 70% Habite-se (R$ 1.092.000)","status":"ATIVO","mapStatus":"disponivel","x":82.38,"y":46.4},{"q":"F3","l":"38","num":38,"fase":3,"entrega":"Jan/2028","m":160.0,"t":"Casa Duplex 160 m² (3 Suítes • 1 Master c/ Closet)","prod":"d160","tipo":"Sobrado","quartos":3,"suites":3,"banheiros":4,"vagas":2,"v":1248000,"va":1248000,"e":93600,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 93.600) + 15x R$ 10.400 obra + 24x pró-soluto R$ 5.885.44 + 70% Habite-se (R$ 873.600)","status":"ATIVO","mapStatus":"disponivel","x":84.4,"y":57.4},{"q":"F3","l":"39","num":39,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":82.1,"y":57.9},{"q":"F3","l":"40","num":40,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":79.9,"y":57.8},{"q":"F3","l":"41","num":41,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":77.8,"y":57.6},{"q":"F3","l":"42","num":42,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":75.6,"y":56.8},{"q":"F3","l":"43","num":43,"fase":3,"entrega":"Jan/2028","m":180.0,"t":"Casa Duplex 180 m² (4 Dorms/Suítes • 1 Master)","prod":"d180","tipo":"Sobrado","quartos":4,"suites":4,"banheiros":5,"vagas":2,"v":1404000,"va":1404000,"e":105300,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 105.300) + 15x R$ 11.700 obra + 24x pró-soluto R$ 6.621.12 + 70% Habite-se (R$ 982.800)","status":"ATIVO","mapStatus":"disponivel","x":73.6,"y":55.3},{"q":"F3","l":"44","num":44,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":71.71,"y":54.1},{"q":"F3","l":"46","num":46,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":67.92,"y":51.7},{"q":"F3","l":"49","num":49,"fase":3,"entrega":"Jan/2028","m":126.0,"t":"Casa Duplex 126 m² (3 Dorms • 1 Suíte Master)","prod":"d126","tipo":"Sobrado","quartos":3,"suites":1,"banheiros":3,"vagas":2,"v":982800,"va":982800,"e":73710,"p":"Fase 3 (Entrega Jan/2028) • Entrada 7.5% (R$ 73.710) + 15x R$ 8.190 obra + 24x pró-soluto R$ 4.634.78 + 70% Habite-se (R$ 687.960)","status":"ATIVO","mapStatus":"disponivel","x":62.24,"y":48.1}]
DEFAULT_LAUNCH_LOTS['newvalley'] = [{"q":"TA-17A","l":"1701","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":17,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":768159,"va":768159,"e":61453,"p":"Entrada 8% (R$ 61.453) + 47x R$ 4.249 + 3 anuais R$ 15.363 + Financiamento ago/30 (R$ 460.895)"},{"q":"TA-17A","l":"1702","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":17,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":768159,"va":768159,"e":61453,"p":"Entrada 8% (R$ 61.453) + 47x R$ 4.249 + 3 anuais R$ 15.363 + Financiamento ago/30 (R$ 460.895)"},{"q":"TA-16A","l":"1601","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":16,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":768159,"va":768159,"e":61453,"p":"Entrada 8% (R$ 61.453) + 47x R$ 4.249 + 3 anuais R$ 15.363 + Financiamento ago/30 (R$ 460.895)"},{"q":"TA-16A","l":"1602","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":16,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":768159,"va":768159,"e":61453,"p":"Entrada 8% (R$ 61.453) + 47x R$ 4.249 + 3 anuais R$ 15.363 + Financiamento ago/30 (R$ 460.895)"},{"q":"TA-15A","l":"1501","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":15,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":768159,"va":768159,"e":61453,"p":"Entrada 8% (R$ 61.453) + 47x R$ 4.249 + 3 anuais R$ 15.363 + Financiamento ago/30 (R$ 460.895)"},{"q":"TA-14A","l":"1402","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":14,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":768159,"va":768159,"e":61453,"p":"Entrada 8% (R$ 61.453) + 47x R$ 4.249 + 3 anuais R$ 15.363 + Financiamento ago/30 (R$ 460.895)"},{"q":"TA-14A","l":"1406","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":14,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":804355,"va":804355,"e":64348,"p":"Entrada 8% (R$ 64.348) + 47x R$ 4.450 + 3 anuais R$ 16.087 + Financiamento ago/30 (R$ 482.613)"},{"q":"TA-14A","l":"1407","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":14,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":804355,"va":804355,"e":64348,"p":"Entrada 8% (R$ 64.348) + 47x R$ 4.450 + 3 anuais R$ 16.087 + Financiamento ago/30 (R$ 482.613)"},{"q":"TA-13A","l":"1301","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":13,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":707832,"va":707832,"e":62418,"p":"Entrada 8% (R$ 62.418) + 47x R$ 4.316 + 3 anuais R$ 15.604 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-13A","l":"1307","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":13,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":756094,"va":756094,"e":64348,"p":"Entrada 8% (R$ 64.348) + 47x R$ 4.450 + 3 anuais R$ 16.087 + Financiamento ago/30 (R$ 434.352)"},{"q":"TA-12A","l":"1201","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":12,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":707832,"va":707832,"e":62418,"p":"Entrada 8% (R$ 62.418) + 47x R$ 4.316 + 3 anuais R$ 15.604 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-12A","l":"1202","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":12,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":707832,"va":707832,"e":62418,"p":"Entrada 8% (R$ 62.418) + 47x R$ 4.316 + 3 anuais R$ 15.604 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-12A","l":"1207","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":12,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":756094,"va":756094,"e":64348,"p":"Entrada 8% (R$ 64.348) + 47x R$ 4.450 + 3 anuais R$ 16.087 + Financiamento ago/30 (R$ 434.352)"},{"q":"TA-11A","l":"1101","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":11,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":2,"v":707832,"va":707832,"e":62418,"p":"Entrada 8% (R$ 62.418) + 47x R$ 4.316 + 3 anuais R$ 15.604 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-10A","l":"1002","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":10,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":659571,"va":659571,"e":52766,"p":"Entrada 8% (R$ 52.766) + 47x R$ 3.649 + 3 anuais R$ 13.191 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-9A","l":"901","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":9,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":659571,"va":659571,"e":52766,"p":"Entrada 8% (R$ 52.766) + 47x R$ 3.649 + 3 anuais R$ 13.191 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-9A","l":"902","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":9,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":659571,"va":659571,"e":52766,"p":"Entrada 8% (R$ 52.766) + 47x R$ 3.649 + 3 anuais R$ 13.191 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-9A","l":"906","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":9,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":723919,"va":723919,"e":57914,"p":"Entrada 8% (R$ 57.914) + 47x R$ 4.005 + 3 anuais R$ 14.478 + Financiamento ago/30 (R$ 434.352)"},{"q":"TA-8A","l":"801","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":8,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":659571,"va":659571,"e":52766,"p":"Entrada 8% (R$ 52.766) + 47x R$ 3.649 + 3 anuais R$ 13.191 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-8A","l":"802","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":8,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":659571,"va":659571,"e":52766,"p":"Entrada 8% (R$ 52.766) + 47x R$ 3.649 + 3 anuais R$ 13.191 + Financiamento ago/30 (R$ 395.743)"},{"q":"TA-8A","l":"806","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":8,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":723919,"va":723919,"e":57914,"p":"Entrada 8% (R$ 57.914) + 47x R$ 4.005 + 3 anuais R$ 14.478 + Financiamento ago/30 (R$ 434.352)"},{"q":"TA-8A","l":"807","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":8,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":723919,"va":723919,"e":57914,"p":"Entrada 8% (R$ 57.914) + 47x R$ 4.005 + 3 anuais R$ 14.478 + Financiamento ago/30 (R$ 434.352)"},{"q":"TA-6A","l":"602","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":6,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":643484,"va":643484,"e":51479,"p":"Entrada 8% (R$ 51.479) + 47x R$ 3.560 + 3 anuais R$ 12.870 + Financiamento ago/30 (R$ 386.090)"},{"q":"TA-6A","l":"607","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":6,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":706545,"va":706545,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.916 + 3 anuais R$ 14.157 + Financiamento ago/30 (R$ 424.699)"},{"q":"TA-5A","l":"502","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":5,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":643484,"va":643484,"e":51479,"p":"Entrada 8% (R$ 51.479) + 47x R$ 3.560 + 3 anuais R$ 12.870 + Financiamento ago/30 (R$ 386.090)"},{"q":"TA-5A","l":"506","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":5,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":706545,"va":706545,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.916 + 3 anuais R$ 14.157 + Financiamento ago/30 (R$ 424.699)"},{"q":"TA-4A","l":"407","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":4,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":691745,"va":691745,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.827 + 3 anuais R$ 13.835 + Financiamento ago/30 (R$ 415.047)"},{"q":"TA-3A","l":"301","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":3,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":627397,"va":627397,"e":50192,"p":"Entrada 8% (R$ 50.192) + 47x R$ 3.471 + 3 anuais R$ 12.548 + Financiamento ago/30 (R$ 376.438)"},{"q":"TA-3A","l":"306","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":3,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":691745,"va":691745,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.827 + 3 anuais R$ 13.835 + Financiamento ago/30 (R$ 415.047)"},{"q":"TA-3A","l":"307","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":3,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":691745,"va":691745,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.827 + 3 anuais R$ 13.835 + Financiamento ago/30 (R$ 415.047)"},{"q":"TA-2A","l":"201","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":2,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":627397,"va":627397,"e":50192,"p":"Entrada 8% (R$ 50.192) + 47x R$ 3.471 + 3 anuais R$ 12.548 + Financiamento ago/30 (R$ 376.438)"},{"q":"TA-2A","l":"202","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":2,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":627397,"va":627397,"e":50192,"p":"Entrada 8% (R$ 50.192) + 47x R$ 3.471 + 3 anuais R$ 12.548 + Financiamento ago/30 (R$ 376.438)"},{"q":"TA-2A","l":"206","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":2,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":691745,"va":691745,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.827 + 3 anuais R$ 13.835 + Financiamento ago/30 (R$ 415.047)"},{"q":"TA-2A","l":"207","m":68.78,"t":"Apto 2 Dorms (1 Suíte)","prod":"apto68","torre":"Torre A Residence","andar":2,"tipo":"Apartamento","quartos":2,"suites":1,"banheiros":2,"vagas":1,"v":691745,"va":691745,"e":55340,"p":"Entrada 8% (R$ 55.340) + 47x R$ 3.827 + 3 anuais R$ 13.835 + Financiamento ago/30 (R$ 415.047)"},{"q":"TA-17A","l":"1710","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":17,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-16A","l":"1608","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":16,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-16A","l":"1609","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":16,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-16A","l":"1610","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":16,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-15A","l":"1509","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":15,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-15A","l":"1510","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":15,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-14A","l":"1409","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":14,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-13A","l":"1309","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":13,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-13A","l":"1310","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":13,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-12A","l":"1209","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":12,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-12A","l":"1210","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":12,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":456502,"va":456502,"e":36520,"p":"Entrada 8% (R$ 36.520) + 47x R$ 2.525 + 3 anuais R$ 9.130 + Financiamento ago/30 (R$ 273.901)"},{"q":"TA-10A","l":"1009","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":10,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":440625,"va":440625,"e":35250,"p":"Entrada 8% (R$ 35.250) + 47x R$ 2.437 + 3 anuais R$ 8.812 + Financiamento ago/30 (R$ 264.375)"},{"q":"TA-8A","l":"810","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":8,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":440625,"va":440625,"e":35250,"p":"Entrada 8% (R$ 35.250) + 47x R$ 2.437 + 3 anuais R$ 8.812 + Financiamento ago/30 (R$ 264.375)"},{"q":"TA-5A","l":"509","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":5,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":437093,"va":437093,"e":34967,"p":"Entrada 8% (R$ 34.967) + 47x R$ 2.418 + 3 anuais R$ 8.742 + Financiamento ago/30 (R$ 262.256)"},{"q":"TA-4A","l":"408","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":4,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":437093,"va":437093,"e":34967,"p":"Entrada 8% (R$ 34.967) + 47x R$ 2.418 + 3 anuais R$ 8.742 + Financiamento ago/30 (R$ 262.256)"},{"q":"TA-4A","l":"409","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":4,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":437093,"va":437093,"e":34967,"p":"Entrada 8% (R$ 34.967) + 47x R$ 2.418 + 3 anuais R$ 8.742 + Financiamento ago/30 (R$ 262.256)"},{"q":"TA-3A","l":"309","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":3,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":437093,"va":437093,"e":34967,"p":"Entrada 8% (R$ 34.967) + 47x R$ 2.418 + 3 anuais R$ 8.742 + Financiamento ago/30 (R$ 262.256)"},{"q":"TA-3A","l":"310","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":3,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":437093,"va":437093,"e":34967,"p":"Entrada 8% (R$ 34.967) + 47x R$ 2.418 + 3 anuais R$ 8.742 + Financiamento ago/30 (R$ 262.256)"},{"q":"TA-2A","l":"210","m":35.25,"t":"Studio com Varanda","prod":"studio35","torre":"Torre A Residence","andar":2,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":1,"vagas":0,"v":437093,"va":437093,"e":34967,"p":"Entrada 8% (R$ 34.967) + 47x R$ 2.418 + 3 anuais R$ 8.742 + Financiamento ago/30 (R$ 262.256)"},{"q":"TA-13A","l":"1305","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":13,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":788054,"va":788054,"e":63044,"p":"Entrada 8% (R$ 63.044) + 47x R$ 4.359 + 3 anuais R$ 15.761 + Financiamento ago/30 (R$ 472.832)"},{"q":"TA-13A","l":"1308","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":13,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":788054,"va":788054,"e":63044,"p":"Entrada 8% (R$ 63.044) + 47x R$ 4.359 + 3 anuais R$ 15.761 + Financiamento ago/30 (R$ 472.832)"},{"q":"TA-11A","l":"1105","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":11,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":743054,"va":743054,"e":59444,"p":"Entrada 8% (R$ 59.444) + 47x R$ 4.111 + 3 anuais R$ 14.861 + Financiamento ago/30 (R$ 445.832)"},{"q":"TA-9A","l":"905","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":9,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":743054,"va":743054,"e":59444,"p":"Entrada 8% (R$ 59.444) + 47x R$ 4.111 + 3 anuais R$ 14.861 + Financiamento ago/30 (R$ 445.832)"},{"q":"TA-9A","l":"908","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":9,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":743054,"va":743054,"e":59444,"p":"Entrada 8% (R$ 59.444) + 47x R$ 4.111 + 3 anuais R$ 14.861 + Financiamento ago/30 (R$ 445.832)"},{"q":"TA-7A","l":"708","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":7,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":690249,"va":690249,"e":55220,"p":"Entrada 8% (R$ 55.220) + 47x R$ 3.818 + 3 anuais R$ 13.805 + Financiamento ago/30 (R$ 414.150)"},{"q":"TA-5A","l":"508","m":54.69,"t":"Loft Duplex com Lavabo","prod":"duplex54","torre":"Torre A Residence","andar":5,"tipo":"Apartamento","quartos":1,"suites":1,"banheiros":2,"vagas":0,"v":690249,"va":690249,"e":55220,"p":"Entrada 8% (R$ 55.220) + 47x R$ 3.818 + 3 anuais R$ 13.805 + Financiamento ago/30 (R$ 414.150)"},{"q":"TB-8A","l":"S807","m":36.63,"t":"Sala Comercial (8º Andar)","prod":"sala","torre":"Torre B Office","andar":8,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":489264,"va":489264,"e":39141,"p":"Entrada 8% (R$ 39.141) + 47x R$ 2.707 + 3 anuais R$ 9.785 + Financiamento ago/30 (R$ 293.558)"},{"q":"TB-8A","l":"S808","m":36.63,"t":"Sala Comercial (8º Andar)","prod":"sala","torre":"Torre B Office","andar":8,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":489264,"va":489264,"e":39141,"p":"Entrada 8% (R$ 39.141) + 47x R$ 2.707 + 3 anuais R$ 9.785 + Financiamento ago/30 (R$ 293.558)"},{"q":"TB-8A","l":"S809","m":36.63,"t":"Sala Comercial (8º Andar)","prod":"sala","torre":"Torre B Office","andar":8,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":489264,"va":489264,"e":39141,"p":"Entrada 8% (R$ 39.141) + 47x R$ 2.707 + 3 anuais R$ 9.785 + Financiamento ago/30 (R$ 293.558)"},{"q":"TB-8A","l":"S810","m":36.63,"t":"Sala Comercial (8º Andar)","prod":"sala","torre":"Torre B Office","andar":8,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":489264,"va":489264,"e":39141,"p":"Entrada 8% (R$ 39.141) + 47x R$ 2.707 + 3 anuais R$ 9.785 + Financiamento ago/30 (R$ 293.558)"},{"q":"TB-6A","l":"S610","m":36.63,"t":"Sala Comercial (6º Andar)","prod":"sala","torre":"Torre B Office","andar":6,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":489264,"va":489264,"e":39141,"p":"Entrada 8% (R$ 39.141) + 47x R$ 2.707 + 3 anuais R$ 9.785 + Financiamento ago/30 (R$ 293.558)"},{"q":"TB-6A","l":"S611","m":38.09,"t":"Sala Comercial (6º Andar)","prod":"sala","torre":"Torre B Office","andar":6,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":503462,"va":503462,"e":40277,"p":"Entrada 8% (R$ 40.277) + 47x R$ 2.785 + 3 anuais R$ 10.069 + Financiamento ago/30 (R$ 302.077)"},{"q":"TB-4A","l":"S409","m":36.63,"t":"Sala Comercial (4º Andar)","prod":"sala","torre":"Torre B Office","andar":4,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":479064,"va":479064,"e":38325,"p":"Entrada 8% (R$ 38.325) + 47x R$ 2.650 + 3 anuais R$ 9.581 + Financiamento ago/30 (R$ 287.439)"},{"q":"TB-4A","l":"S410","m":36.63,"t":"Sala Comercial (4º Andar)","prod":"sala","torre":"Torre B Office","andar":4,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":479064,"va":479064,"e":38325,"p":"Entrada 8% (R$ 38.325) + 47x R$ 2.650 + 3 anuais R$ 9.581 + Financiamento ago/30 (R$ 287.439)"},{"q":"TB-4A","l":"S411","m":38.09,"t":"Sala Comercial (4º Andar)","prod":"sala","torre":"Torre B Office","andar":4,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":492856,"va":492856,"e":39428,"p":"Entrada 8% (R$ 39.428) + 47x R$ 2.726 + 3 anuais R$ 9.857 + Financiamento ago/30 (R$ 295.713)"},{"q":"TB-3A","l":"S311","m":38.09,"t":"Sala Comercial (3º Andar)","prod":"sala","torre":"Torre B Office","andar":3,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":482250,"va":482250,"e":38580,"p":"Entrada 8% (R$ 38.580) + 47x R$ 2.668 + 3 anuais R$ 9.645 + Financiamento ago/30 (R$ 289.350)"},{"q":"TB-2A","l":"S208","m":36.63,"t":"Sala Comercial (2º Andar)","prod":"sala","torre":"Torre B Office","andar":2,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":468865,"va":468865,"e":37509,"p":"Entrada 8% (R$ 37.509) + 47x R$ 2.594 + 3 anuais R$ 9.377 + Financiamento ago/30 (R$ 281.319)"},{"q":"TB-2A","l":"S209","m":36.63,"t":"Sala Comercial (2º Andar)","prod":"sala","torre":"Torre B Office","andar":2,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":468865,"va":468865,"e":37509,"p":"Entrada 8% (R$ 37.509) + 47x R$ 2.594 + 3 anuais R$ 9.377 + Financiamento ago/30 (R$ 281.319)"},{"q":"TB-2A","l":"S210","m":36.63,"t":"Sala Comercial (2º Andar)","prod":"sala","torre":"Torre B Office","andar":2,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":468865,"va":468865,"e":37509,"p":"Entrada 8% (R$ 37.509) + 47x R$ 2.594 + 3 anuais R$ 9.377 + Financiamento ago/30 (R$ 281.319)"},{"q":"TB-2A","l":"S211","m":38.09,"t":"Sala Comercial (2º Andar)","prod":"sala","torre":"Torre B Office","andar":2,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":482250,"va":482250,"e":38580,"p":"Entrada 8% (R$ 38.580) + 47x R$ 2.668 + 3 anuais R$ 9.645 + Financiamento ago/30 (R$ 289.350)"},{"q":"MALL","l":"L07","m":82.88,"t":"Loja Comercial Térreo","prod":"loja","torre":"Mall Térreo","andar":0,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":1299328,"va":1299328,"e":103946,"p":"Entrada 8% (R$ 103.946) + 47x R$ 7.188 + 3 anuais R$ 25.987 + Financiamento ago/30 (R$ 779.597)"},{"q":"MALL","l":"L08","m":126.99,"t":"Loja Comercial Térreo","prod":"loja","torre":"Mall Térreo","andar":0,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":1990850,"va":1990850,"e":159268,"p":"Entrada 8% (R$ 159.268) + 47x R$ 11.013 + 3 anuais R$ 39.817 + Financiamento ago/30 (R$ 1.194.510)"},{"q":"MALL","l":"L10","m":102.31,"t":"Loja Comercial Térreo","prod":"loja","torre":"Mall Térreo","andar":0,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":1424489,"va":1424489,"e":113959,"p":"Entrada 8% (R$ 113.959) + 47x R$ 7.880 + 3 anuais R$ 28.490 + Financiamento ago/30 (R$ 854.693)"},{"q":"MALL","l":"L11","m":72.31,"t":"Loja Comercial Térreo","prod":"loja","torre":"Mall Térreo","andar":0,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":1006791,"va":1006791,"e":80543,"p":"Entrada 8% (R$ 80.543) + 47x R$ 5.569 + 3 anuais R$ 20.136 + Financiamento ago/30 (R$ 604.075)"},{"q":"MALL","l":"L12","m":185.91,"t":"Loja Comercial Térreo","prod":"loja","torre":"Mall Térreo","andar":0,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":2588474,"va":2588474,"e":207078,"p":"Entrada 8% (R$ 207.078) + 47x R$ 14.319 + 3 anuais R$ 51.769 + Financiamento ago/30 (R$ 1.553.084)"},{"q":"MALL","l":"L13","m":110.3,"t":"Loja Comercial Térreo","prod":"loja","torre":"Mall Térreo","andar":0,"tipo":"Comercial","quartos":0,"suites":0,"banheiros":1,"vagas":0,"v":1535736,"va":1535736,"e":122859,"p":"Entrada 8% (R$ 122.859) + 47x R$ 8.496 + 3 anuais R$ 30.715 + Financiamento ago/30 (R$ 921.441)"}]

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


CONDO_LAZER_SEO = {
    "guestier": ["Portaria 24h", "Praia Privativa", "Acqua Park", "Piscina c/ Bar Molhado", "Spa & Sauna", "Arena Beach Tennis", "Quadra de Tênis", "Cinema ao Ar Livre", "Restaurante Temático", "Trilha de Caminhada"],
    "harmonis": ["Portaria 24h", "5 Clubes Exclusivos", "Clube de Golfe", "Clube dos Lagos (Pesca)", "Clube Reserve", "Clube Social & Restaurante", "Clube Sports", "Parque Urbano 240 mil m²", "Rede Elétrica Subterrânea"],
    "tambore": ["Portaria 24h", "Clube 7 mil m²", "Piscina Raia 25m", "Academia Fitness", "Salão de Festas Gourmet", "Quadras de Tênis", "Quadra Poliesportiva", "Campo de Futebol", "Ciclovia"],
    "alphaville": ["Portaria 24h", "Clube Completo", "Piscina Adulto/Infantil", "Academia", "Salão de Festas", "Quadra de Tênis", "Quadra Poliesportiva", "Campo de Futebol"],
    "lago sul": ["Portaria 24h", "Lago Contemplativo", "Pista de Caminhada", "Quadra de Tênis", "Quadra Poliesportiva", "Salão de Festas", "Academia"],
    "villaggio": ["Portaria 24h", "Salão de Festas", "Quadra Poliesportiva", "Quadra de Tênis", "Playground", "Pista de Caminhada", "Área Verde"],
    "terre di toscana": ["Portaria 24h", "Piscinas", "Sauna", "Academia", "Salão de Festas", "Beach Tennis", "Quadra de Tênis", "Coworking", "Área Verde 40 mil m²"],
    "spazio verde": ["Portaria 24h", "Piscina", "Academia", "Salão de Festas", "Espaço Gourmet", "Quadra de Tênis", "Playground"],
    "terracota": ["Portaria 24h", "Piscinas Climatizadas", "Academia Completa", "Salão de Festas", "Beach Tennis", "Quadra de Tênis", "Pista de Caminhada 3 km"],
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
  .kpi small{display:block;font-size:.68rem;color:var(--mut);text-transform:uppercase;font-weight:700}.kpi strong{font-size:1.15rem;color:var(--gold2)}
  .faq h3{margin:10px 0 4px;font-size:.92rem;color:#fff}.faq p{margin:0 0 8px;font-size:.82rem;color:#cbd5e1}
  .bc{font-size:.74rem;color:var(--mut);margin-bottom:10px}.bc a{color:var(--gold2);text-decoration:none}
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
  <a class="nb" href="{SITE_URL}/mercadao-gourmet-bauru.html">🍷 Mercadão Gourmet</a>
  <a class="nb" href="{SITE_URL}/guestier-duplex-bauru.html">🏡 Guestier Casas Duplex</a>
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
    if area > 0: pills.append(f"📐 {int(area)} m² construídos")
    if terreno > 0: pills.append(f"🗺️ {int(terreno)} m² terreno")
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
    if val > 0:
        ld["offers"] = {"@type": "Offer", "price": int(round(val)), "priceCurrency": "BRL", "availability": "https://schema.org/InStock"}

    yt_id = str(item.get("youtubeId") or "").strip()
    yt_shorts = bool(item.get("youtubeShorts"))
    has_360 = bool(item.get("hasTour360"))
    if has_360: pills.append("🌐 Tour Virtual 360°")
    if yt_id: pills.append("🎬 Vídeo do Imóvel")
    video_ld_tag = ""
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
        video_ld_tag = f'\n  <script type="application/ld+json">{json.dumps(v_ld, ensure_ascii=False)}</script>'
        ar = "aspect-ratio:9/16;max-width:340px;margin:12px auto;" if yt_shorts else "aspect-ratio:16/9;margin:12px 0;"
        yt_embed_html = f'<div style="width:100%;{ar}border-radius:14px;overflow:hidden;border:1px solid rgba(212,175,55,.35);"><iframe src="https://www.youtube-nocookie.com/embed/{yt_id}?rel=0" style="width:100%;height:100%;border:0;" allowfullscreen loading="lazy"></iframe></div>'

    bc_mid = f'<a href="{SITE_URL}/bairros/{bairro_slug}.html">{html.escape(bairro)}</a> › ' if bairro_slug else ""
    bairro_btn = f'<a class="btn btn-e" href="{SITE_URL}/bairros/{bairro_slug}.html">📍 Ver Preço/m² e Mais Imóveis em {html.escape(bairro)}</a>' if bairro_slug else ""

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
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>{video_ld_tag}
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-BTB03PK7LE"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-BTB03PK7LE');</script>
  <style>{BASE_SEO_CSS}</style>
</head><body>
{_seo_header()}
<main>
  <div class="bc"><a href="{SITE_URL}/">GUILD IMOB</a> › {bc_mid}{html.escape(h1[:48])}</div>
  <article class="card">
    <h1>{html.escape(h1)}</h1>
    <div style="font-size:.86rem;color:#cbd5e1;">📍 {html.escape(bairro)} — {html.escape(cidade)}</div>
    {f'<div class="price">{html.escape(val_str)}</div>' if val_str else ''}
    {f'<img class="hero-img" src="{html.escape(img)}" alt="{html.escape(h1)}" loading="eager">' if img and not img.endswith('favicon.png') else ''}
    <div class="pills">{''.join(f'<span class="pill">{html.escape(p)}</span>' for p in pills)}</div>
    {yt_embed_html}
    <p style="font-size:.9rem;color:#e2e8f0;white-space:pre-line;">{html.escape(body_desc[:1400])}</p>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:16px;">
      <a class="btn btn-g" href="{html.escape(target_url)}">🏛️ Abrir Galeria Completa, Mapa e Simulador →</a>
      {bairro_btn}
    </div>
  </article>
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

def main():
    req = urllib.request.Request(f"{API_URL}?action=getImoveis", headers={"User-Agent": "GUILD-IMOB-SEO-V3.1"})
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

    # 2. TODOS os lotes disponíveis dos lançamentos (Harmonis, Guestier, Drive live ou tabela padrão)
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
            b_key = _norm_txt(meta["nome"].split("—")[0].strip())
            if b_key: by_bairro.setdefault(b_key, []).append((item, slug))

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
    SKIP_ROOT = {"index.html", "anunciar-imovel-bauru.html", "preco-m2-bauru.html", "simulador-financiamento-bauru.html"}
    LAUNCH_PAGES = {"harmonis-bauru.html", "guestier-3-bauru.html", "mercadao-gourmet-bauru.html", "guestier-duplex-bauru.html", "new-valley-bild-bauru.html", "vitta-azure-bauru.html"}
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

    xml_lines.append("</urlset>")
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write("\n".join(xml_lines) + "\n")

    print(f"SUCCESS V3.3: {len(items)} imóveis/lotes + {len(valid_bairros)} páginas de bairros/condomínios + sitemap.xml ({len(xml_lines)-3} URLs) gerados!")

if __name__ == "__main__":
    main()
