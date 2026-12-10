import base64
import math
import os
import random
import struct
import wave


WALKING_STEP_WAV_B64 = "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sACvAZgAigDXADEA9wCnAT8AjQDDAA0BvQBNAS0B5ADIACUBMwFcALcAZwCAAUYBdv/i/2AAPAKhAd8AcgEtAQcBAAHRAMMAfwDdANcAIAGQAGwB2gDcAFAAAADeAGEA3AAPAfkAhwAQAaoAcwHSAIAA3wBHAU4BjQCyALEAjwBmAVUBOAFrAAAAwADjABoBaAF9AGUA+ABsAXsAYQCkAIoABwGSALEAFQHwAAQBKQG0AKAAWwBRAGYA9AAtAWwB+QAbAXgBRwGTALgAVgBRALcAkgD0AMAAeADKAMYA/wB2AL8AsAAoAP4A/AA9AMEAGgHRALgAIgGlAIgAqQCtAD8AlgCxANEAEAA2AC8B6QDDAP4AEQE/AW8BVgFVABkABAEdAdUAygB2AT4B4wARAU4B1gBSASsBkwBFAE4AaACxAA0BEAETATYBzQAVAfMA5wBZAb8AOgALAeAAuABxAP8A3wAcAckAzgAzAfgAowCGAYsAJgG/AGEBaQFMAV8BKQD1AOEA+gC5AEkAVgETAFcBDAF9AfUAMQEOAeQAYQG8AAIBswDGAIYBMwHDAGcAjQAfARwBWgCOAGIB6ACyAFoB1gAJAZsABAHdAGAAqQCcAOgAkwDvAG4BzAFX/2UA3wBwAc0AhAALAQgB1ABaAW8BlgCAANUATAC7AF8A5wA9APAAxgDZAQIBjgH0AGUB2/9IAdz/CAEKAfMAhwGuAEgAFQERAY8A+gChAKcACQG5APAA/QCxALMAPAFRAfkAKABDAKgArQDsARwByADNACoBigAXACIBuwC0AAQA1gDvACIBRwD1AD4B2ADKAJj/EQHyAEYARgDGAgUDIwJjAcACGQFoAA4AhQG3/1P/dACj/+P+m/9tACgAqABBATkA/P8ZAZ4ACwEhAeYAkQBqAnEA0gAvAbAA/AAjAUcB1QBdAJoA/gDRAEcBbAFDAFAA/QA5ATIA7wAXARUBlAAYAfwBHQCRAN8A2QAFAWoAqAC0ARoAYwCQAGMBvwBCAOgAtwDAANEAzgDNACgB1wC9AI0AxwDGAKMAowCxAMEAyQDqAKQAWQEXAUcBHAGRALsAsQC3AKEA6QAsAcMAQwExARgBqgCmAEAAzADZAAEBFgEhATkBtgCWATUB2wD3AP0AIQHLAG4AiwBUAO0A0wC6AP4A2ADkAAQBEQHJACEB6gDjAMMAAwEHARUBUQEYATsBGgHhABgBBgFnAfoAbwEMAXUBgADEALEA6wARAYsBQwFPAZQAOgEPAdYAagFeAO0BywBDAbMAcAEXAWUBFQFkAS0BVwElAVUBAwEFAZkB/wAHAToB8QBqAdUAfwHVAMIBEQHpAOIAKgE6ATkBFQH6AHABmQFkAYoBBgFAAXMB/wDsANYA6QBXASoBAAHcADYBtAHLAQ8BKAEUAaABGgHqAOsAAwEiAe8AJgEmASoBMQEnAQwBMQEIAUMBPQFXAWoB6ABOARUBPQEkASYB+ADBAP8AjAFvAfAAgwGyAWcBPADIAE8BNQFuAfkB8wATARsBPAE6ATsBZgHzANsAKQEYARQBQwFyAdsA6QDcADcBUgEFAaMB/wAHAdYARQHnAAABMQHbANYAHQGDAYsBtgDgAL8AngDRAGcBTAEcAToBVwE1AX0BSAF/AQ8BxQD5AM8AEAHqAFUB7ADIAJYATAH9AOoA4wDFAIAAuQD6ABUBIwFMAQwBCAE1AWgBTAEjATYBVgEeARMBmwFIAQMBCQHwABEBUgE3ATsBJAFNAT0BMQEIAfwAxgDoADoBVgESAQoBVQFcAWMBZQFYAVsBKgFwAfEA0gDAACYB/ABBAS0BPQErAewATAFDAW8BaAFVAS0BFQE4AQ8B6gDkAJ4B3AHfANABm/9FAPwBMALTAMgBpwF+APL/IAFeAfwAXgFeAbUBKAEXAQQBYwEWAcwASQEVAR0BCAEkAVsBMwH/ACMBGQEQAREBRgEUAWcBKwHwAFQBTAFQAR8BAwHeAPoA/wBkARgBUQFJAfgAIwEWATEBYAGvASMBGAEuAaEB6AAMARQBwQDrAL8AMQEsATYBzgCdATABRwFVAfoALwH8AMkA5QAIAfoAMgFXATIBFgHXAAMB6QDMAAwBOAG5AFYB9QBGAev/KwCeAu8CZgAWANIAWgFeAXgBqgFwAY8AQACSALUAwwDNALsADAHfAHwAAwGgACwBTQERAdcA0QDoAL4AzADDANYAtgCFAMAA1ADfANEA0QDjADYB0QCRAJoAzwDxANYAvwA6AR8B3wABATEB+QCvANkArQCrAFkAgQCBAJ4AowDoAAkB5ACcAMkAEwGoAJoAlgDvAP8AFAGTAPEA8QC7ALUArgDtAMwAiwC4ABIBEQHMAMgAzACaAIsAgQDcANIAlgDjAPcA4wC6AMsA+wAaARoBnwBkALcAjAClANIAuABfAXT/hAQhANb9qv/qAj7/kP41AmcCx/+9/68ClAHY/5oARgFpAP8AaABFABkAyADEABQADgDDAEUAqQCeALoAsQCyAOUApgAMAeIADAF+AD4AaADWAKAAewAyAF8AggBWAMYAAwHDAJkAYQBNAGQAgAC8AHwAkQBcAFEAugCXAE4AKACtAG0AcgBrAD8AdgBkALoAXACIAJEAaQCwAEYAgQB2AKIAowCBAKgAZQCqAIQAsAB+AK8AjQC6AEcAUQCoAIEAfgBgAHwAPQA9AD8AZQBGAGoAWgBzADIAVgBpAEsAZwALAH8AjgCUADQATwBHAA8AQQCAAEAALAB3AEIAJABQAJUAbQBVAFYAeQApAFUANwBgADsAKQBLAEoAVQA3AEwAQQA5ABsANQA3AC8A9P9iAE8AWwB4AH8AlgDz/2QAfADA/sgAKwA2/4X/p/+//4r/8QCJAHf/rACfAC0Awf/U/w0AAwD9/20ADQAvAP3/PQAtABgARgDu//L/HQBiAP7/2v+s/xkAZACt//n/uP8eAKz/2P/B/3MA9P/p/9n/2f+T/83/JADq/+//4v/p/7f//v/4/+X/BQDf/+//sv/u//f/x//U/8//2v/q/83/7f8FAOj/IgCn/7j/vP/H/+z/+//p/9L/EQDP/7j/vP+3/6r/h/+v//f//v/j/8z/p/+s/5//9v/6/8X/h/9v/4H/AAASAAIA3v+G/6r/CQDP/7T/fP+b/8L/rv/R/8n/lv9e/8H/xf+T/5z/vP/a/4X/b/9//6X/oP9//43/u/9d/3j/pf+n/4P/Y//J/7D/2f+t/8j/mP+T/9T/rv+v/4r/0/+i/6j/tv+7/8j/wv/c/8X/nv+f/9P/uP+y/6L/zv+e/8D/fv+i/53/q/+6/5P/vf+K/4z/vP///5z/0P+G/5D/uP9s/6b/r//H/6H/jP+Q/8D/d/+F/7v/fP+R/4b/kf+g/4//lv+V/8X/mf+//7n/rf+g/6j/t/+p/4//vP+m/7X/gf+q/7n/k/9A/8v/c/+S/8L/cv97/4b/kf+B/3v/h/9p/5j/gP9V/6P/fP9V/3P/gP+l/3D/S/9i/4D/ff9i/1H/ZP9j/1n/b/9P/2X/bv9n/4r/cf9Q/23/bv9s/2//a/9J/2r/Yf9Z/0T/WP9N/2P/fP9q/0L/Z/9t/1j/W/+v/wb/c/9R/3j/Qf9P/3z/Zv+Z/1v/NP9a/0//hP98/2//bP9Z/0f/Vf9K/0L/PP9J/0L/NP9F/0b/Y/+O/23/Q/8v/2b/U/9G/2//Xv/9/kD/Yf84/xz/Pf8h/0//Yv8u/0r/Uv85/y7/Qv9Y/zH/Bv8z/xT/Uv82/z//Nf8v/yL/Of80/1X/Pf90/1L/Xf9h/wj/If8M/+z+6/4E/x3/Yf9S/1P/Nf9k/3H/U/9F/1v/T//8/gr/EP/s/vH+Av8p/1n/aP9Y/yH/K/8h/yX/Df8P/xT/Jv/y/hT/Qf9O/w//Hf8n/zL/Lv9L/y//Af8E//T+If8a/xH/KP8b/yH/EP8O/xL/Kv8Z/w//Ef8d/yz/HP8w/xX/GP/7/vj+Mv/Y/jP/Kf9F/1//W/+E/xr/Bf8W/0H/FP/w/t3+C/+p/h//Zv9R/13/wv7i/vb+6/5C/z7/KP8R/z3/M//x/vz+MP/r/gb/F/8r/yH//P73/vT+KP8U/wb/TP8w//P+ef6Y/kb/Xf8d/+P+m/7h/iL/F/8P/9D+v/7//h7/yP4E/wf/6/79/vT+Gv/+/tP+7P7g/v7+0/76/v3+rf7c/rb+kP74/qz+q/63/vj+tP4v/7H+Gv+6/rT+yv7i/vP+7/7Y/sD+H/+9/sX+t/67/oX+g/7F/tj+Bf+9/uL+Kf+4/sj+k/6D/rj+w/3A/6r/G/40/sX/Tv5o/hv/ef7R/nH/nf7G/qv+FP+E/sv+FP+0/p/+rv5W/gz/wv4B/7H+8v7k/qb+0f6u/rn+/f7H/s/+xv7V/tP+9P7P/rP+qf62/vX+0f7C/sL+yP6Y/sL+2P7C/sL+xf7E/vH+yf7l/tP+rv6+/sb+2f7P/tr+6v7Y/oD+oP7b/rj+zf44/6n+lP6i/tT+MP8C/73+L//3/mz+0v6l//H9mP5v/sr+5v6u/uT+QP/w/rf+3f7A/sb+7/7P/tj+8P7l/sL+3v72/tr+0/7G/sT+z/7R/rT+1P7I/sb+8/73/s/++P78/gL/1/79/u3+6P7P/tj+2P7i/un+A//0/gD/5/7q/uz+6/7q/tb+8f4E/+v+6f7Y/g7/7v7a/uf+y/7x/mb9zf95/0j/Lv+e/lr/vf7m/l/+O//n/s/+rv4I/xj//P6G/sX+GP/w/rj+5P7d/sD+/v74/t3+4/7U/qT+JP8A/+T+CP/u/vH+7v7F/tz+8/7W/sH+2P7y/t7+2v7g/uf+0/7U/vP+4v7b/uX+2P7U/vL+1/4F/+j+4f7s/sf+z/7O/vT+3v68/tP+5P79/vb+3P7R/r3+8P7r/sH+sv6h/rL+9P4Z/9D+tP7g/sz+A//C/qb+ov6j/sT++v7h/uz+6f7q/tD+of7P/tT+s/7T/tL+5v7t/uf+3P7m/g7/8v7R/ub+1/4l/+H+9P7m/rf+8f70/s/+2/74/sv+5f4H//H+5/7T/t/+9f7Z/tb+9v7t/sz+Bf/Q/uj+5f7d/vX+/f4K/wP/2/4L/wb/A/8I//7+5/7+/v/++P70/g//Cv8G/+P+HP/l/kb//v4M/wH/FP8X/yP/Hf8G/zT/Jf8X/wr/Gv8f/zj/Gv8Q/xP/Lv8a/y//PP8L/9H+Gv87/4n/sP9f/yT///61/rb+yP4d/zX/FP9g/0r/Kf8Q/wD/Pv84/3z/Vv8t/zT/K/8d//3+B/8m/xv/J/8q/xT/Ff/9/gv/Q/8q/2v/iv98/1X/PP8h/x3/WP9C/0z/Uv9D/1H//f7+/lP/7/7+/ib/Nf9M/zj/T/9B/+T/r//8/k3/Jv9k/5P/af8Q/x3/lP+l/2v/XP9P/0j/Pf9T/1P/Tf9k/z3/R/+K/4L/cv9y/3P/lv9s/3f/iP+k/7n/ZP9N/4H/Zf+M/5r/sf+g/5j/hv+N/4b/hv+O/5j/d/+R/7n/xP+9/5H/nP+l/6f/iv+f/6//zP+z/7//pv+w/57/o/++/6P/t//B/8b/q/+z/8b/vv/R/77/tf/I/9L/3f/J/7v/xv/g/9f/2v/p/+H/3//W/+7/x//U/+z/yv/d//D/4//l//r//P8GAOX/y//Y/9z/8P/J/6v/2P///7z/y/82AAQA0f8UAMP/HwDh//H/SQAiAFoA/P/y/8P/pf8KABYABABXAC0A7/83AAAAfP8GADEAHwBGACwAJAApADsAFgAEACAAEAAwACgAMgA0ADsAKABOAFsASQBeACkAKQA2ADAAGwA3ADgASgAzAFAARABZAFAAZwB9AD8AYQBsAFUAdgBmAGQASQBfAFYAOQBaAGcAiwBuAHgAXgBEAIkAkQBaAF8AYgBWAFoASgBwAGMAhAB8AGsAnACRAIgAfACMAJgAcQBtAHQAnwCMAJkAdwCcAIMAaQBgAHwApwCIAIgAsACsAJQAjQCfALkAogCaAJAApACQALEAwwCMAMUAqACTAKoAwwClAJoAsQCNAL4AowCiAJ4AkQDDALcAtwCkAJ8AwwC4AKoAwwCiALEAuADGAM0ArAC0ANAAyADEAKsAmgC8AL4AtgDMAAIB6ACiANQAlQDtAHsAuQCGAK8A8wAcAXsAUQAaAeQA2wDqAPsAiABuAJsA8AB/AK4A9wD/AK0A0ABdAKMAsgFzAJkBggFFAPAAlADiAP//HQH/AIIAzQCsABABvwDu/ygBVAFKAPwAAwHSACoBrwCnAIgA5gC/AJcA4gDnAL8AsAC7AKsAswCwAMwA4wDjANYA1ADNAMIABQHVAMIA4ADgALMAhwDBAMIA5ADlAPwA5ADVAN8A0gC/AN8AwQDpAOgAkAHNANAB7v8yAOgAFwGtANYAegAXAS4BQwHfANYADAGzAPAAMgEVAT4BfwH1ANEA9gAMAToB2gD0AMkATAFHAcgAxQC0AAMByABKALoAawEPAdoAwAEgAZYAlgB/AbQAVgB6AN8AvQAIAQgBmwDxAMMA2ADXAMcAowDXAPMAuwCaAMwA0gDjAL0A/wC1AOcA5AC1ALoAswDqAMwAywDPALUAvwChANgA3wClANwA7ADeAOYA4wDEAL4A1ADlAMkA1gDGAPAA3wC9AN8A0QDRAL0A0QDSAMAAxwDoAOMAxgCuANkA7QCkALMArQC6AOcAtgCIAJgAqQDAAPAAnwDIAOMAtQDGANoAtQCaAOMAmgB1ALYAtgCrALsABgGcAIoAWwAuAfwAxAD+/60AjACRAMMA5gDtAK0AtgCLAJ8AmgClAJ8AqACxALQAoQCZALAAsAChALoArQC0AMEAmQBwAJsAoACTAJMAlgCVAJoAmgCwAJAAnACOAJYAogCUAJcArQDIAIgAVgACAUgAqACZAJYAewCcAH4AlACNALIAugDKAKAAtgCmAIoAhQCNAHgAiQBxAHUAjACIAIQAcACXAH0AggB6AIQAjwCEAHQAhgB6AGsAdQBrAFoAWABRAGUAYABbAGQAdABwAFYAUABjAHgAaQCIAI0AawBvAF8ASABbAGgAWABzAHwAfwA/AFYARABRAFsAdgBXAFMAXgBSAFEASQAsADwARwBBAD4ALwA7ABkALAAaABYAIwAnACoAIgAYAB8AIwApAB8ANgAtABYAGAAYADsAHwAHABAA/f/w/xQADAAFAAAA9/8FABsAFgAiACQAEgAfACkAEAATABIABwAdAC0AGwAUABEABwAWABEAAAD9/+7//P/4/wIAAgAAAAQA9//3////+v/8//n/9/8GAPL/9//o/wQA8//x/+r/6f/j/+r/5f/U/9//5v/B/9j/zv/B/6X/YQDw/zr/GACG/wsAzv/l/9r/3P+y//T/6P+3/8j/2P/m/9j/5f+w/8//0f+E/7n/7v/n/9P/2P+H/6v/0P/V/67/uP/D/8n/u/++/7j/o/+u/63/of+s/6r/ff+P/5v/ov+h/6f/nP+R/7D/mP+Z/53/mP+Y/5P/nP+Y/5X/iv+T/5r/lf+C/6X/of98/7v/ev94/63/gv+Z/33/eP+m/4L/m/+W/5D/fv+I/5L/f/9w/5D/iv+B/4//d/+L/5X/gf+B/4r/bv9u/4P/av9q/2r/gf9v/23/e/96/3P/g/91/2L/h/9n/2j/fP9G/5r/rfxnAUD/zv8VATb/L//F/9T+4v50AP3+Ov/v/on/yv8b/2L/k/8U/4j/Vv84/2f/Jv9z/0H/T/+j/zP/Nf9T/1j/Rv9G/zD/Sf85/5T/G/9W/0n/c/9R/1r/X/9q/2b/cv82/yj/FP9e/6v/t/9q//P+/P46/+P+ZP+T/3f/bf9s//z+Hf8b/0H/NP9X/z7/DP9W/z7/KP/P/hD/Yf+G/03/Kv8I//r+Tf9o/2T/Hv8Y/zj/Cv8g/0v/Tf8x/wb/+v5D/1P/GP9A/1X/CP/7/kr/Rv9g/5H+Av8P/1v/Hv+i/in/X/8aAHX+hv4h/3v/4v60/ef+egAAANr+6P69/rL+AP9D/+r+sP+z/vr+Pv+N/nP/Pf85/gX/l/8V/3P/Cv4l/nT/gf8q/0L/Lf9X/xf/Bv9S/zn/D//l/vj+BP8o/x3/JP/r/tj+9v7v/gT/If84/zz/5v4H/+D+7/71/uj+Dv8v/w3/D//+/v3++P71/hT/7f74/uv+6/4O/wP/E/8d/yP/Iv8O/w3/AP8I/xD/E/8P/yD/Gv/9/gD/9f7v/gH/8v7y/ub+E//8/g//A/8N/xj/Af8P/xj/Bv8X/xL/Dv8M/wj///7r/g//9P7v/v7+Af/4/gr/8f4c/wP/C/8C/yL/Av8f/xj/Av8q/wf/F/8l/yX/Bv8e/yL/AP8Q/w3/HP8N/xz/H/8W/xT/Jf8Y/xP/QP8i/yz/SP8H/+P++P71/hH//P4o/wL/Kv8U/2f/Xf/r/gj/Of8m///+Ff8J/yv/Ff8V/x//GP8n/zT/H/8t/zX/BP8n/1H/Gv8C/x3/Ev8e/zP/I/8t/xX/L/8j/yn/Jv8m/yP/O/8v/zj/N/8t/zD/OP9J/0X/Qv89/0b/Qf84/z3/Ov80/0n/O/9B/0H/PP8+/0r/Qf87/0X/S/9X/0r/T/9G/0b/Pf9G/z3/OP8z/z3/MP81/zr/Mv88/zj/Q/87/z7/Tv9n/xv/W/8o/2D/Jf9P/1L/Qv9m/1j/U/80/zj/WP9K/0b/av9e/2//Rv89/0b/L/8s/zT/WP9t/2r/Xf9v/4H/WP8p/zT/Rf9m/zn/Rf9P/0P/S/9C/zz/Vf9m/0//Xv9M/0v/Vf9K/0L/Tf9P/1j/bv9T/2X/Xf97/1v/Wf9h/1X/Rf9L/1X/Qf9D/1r/WP9T/13/XP9v/2P/Xf9T/2b/av9V/0j/Xf9L/07/Yf9h/13/fP95/3L/X/9n/2r/ZP9n/13/UP9W/2z/cf9h/2L/Y/9u/2X/e/9w/3z/dv92/2j/jv+O/3b/d/+Y/5H/cP+H/4T/Y/92/4P/gv92/4j/gf+K/5X/lv+l/6H/m/+Z/6H/lv+U/5r/cv/f/3v/jP+1/67/uv+h/6//gv+f/6X/p/+V/87/tv/I/6D/p//K/7L/xP+T/6X/r/8aANL+hQD9/i0Am/9A/ysAQ//E/9z/r/+1/7z/jf/W/9j/vf+9/8n/m//F/4r/tP+q/63/uP+//7D/rP+p/6H/sP/A/6j/n/+h/5z/rf/C/7v/sP/Y/77/uv/B/7j/xf+8/4//pP+3/7P/pf+t/6//sv+z/6H/vP+o/63/vf++/7D/tf+9/6n/tv+r/6j/tv/A/8r/sf/G/7z/pf+3/7b/sP/F/7D/tP/O/8P/y//L/9X/1v/I/8X/3P/W/9X/zv/Y/+r/4f/S/9z/4//e/8X/3P/N/9z/z//O/8r/4P/Q/8z/4f/H/9X/4P/h/8X/z//O/73/sP+8/7P/uv+q/6v/vv+y/7j/of+j/6//tv+l/7H/uP+h/4v/1v+f/7v/mf+w/57/tv+c/5r/pP+4/6X/kP+e/1v/nv/I/1z/rf+L/5H/tf+q/5P/if+h/5X/fv+R/6T/kP+p/6H/kP+A/4//pP+Z/5b/k/9//47/mP+Y/6X/qP+m/6T/oP+f/7v/pf+z/6n/nv+v/7j/of+s/5X/r/+d/8r/mf+e/87/k/+q/8H/m/+a/5r/tP+z/5H/l//A/7j/nv+e/4v/g/+8/7n/j/+b/6P/kv+k/33/fP+H/4//iP+r/87/h/9I/7b/wf9Z/zj/xv+s/4D/f/8FAIr/af8oAB3/A//n/5z/e/+e/+z/Qv8B/wwA3//+/jn/2f+x/3n/BgCX//b+Uv9bAMv+Kv+5ABP/j/94/7P/tf+l/9r+NgAl/vr/NP+x/l7/mwBX/2EAu/9G/7n/Rf8AAKL/iv+c/5//kf9b/4//aP+i/87/0f+k/9X/jf+v/7X/fP9w/6b/sf+q/5n/rf+z/53/o/+a/3H/iP+N/4v/kP+T/4z/c/+c/7j/q/+q/6X/sf+9/6//nf+c/7H/sP+v/7D/r/+i/6D/p/+v/5//rf+h/6D/mf+z/53/qv+//7j/s/+x/63/t/+9/7//qv+l/6H/r/+a/67/tP+m/6T/qP+e/7D/p/+V/5r/rP+Y/5v/q/+s/5X/qP+U/4P/oP+c/43/rf+p/7b/vP+g/6v/r/+u/7P/sv+b/63/p/+g/6r/of+g/63/tP+2/5z/3P+d/4b/wf+8/5z/tf+O/7v/tP+s/7f/q//l/63/sf/I/7j/zv+3/8n/rv/H/7v/tP+5/8L/sv+l/8b/t/+q/57/qv/X/+3/xf/R/8//5f/P/93/4f/J/7P/v//l/+T/3P/Y/+L/0P/O/9z/xf/c/87/3f/X/9z/5v/P/8v/2f/P/9r/xf/s/9j/0//T//f/7//U/8r/vv/P/+r/1v/O/9X/1f/E/87/2P/T/9P/0f/Y/9H/yv/N/87/xf+z/8z/xf/D/7f/wv+8/+H/2P/K/9D/wv/c/7P/uP+q/7r/zf/X/87/0f/O/73/Uv9NAXUAGAQ+DK7viRG0/Sv9Vg1u7tr/vwVq++7yPPBS+boFfPsk/1UBHQ2vB6UJsPhj/j4AnwiC/NT7gQLN//P6pPxLAi766f+YAaj8FP+HAfoACwDSAH3/kQBaAXkA2gDo/ysCdAHh//D/h/5dBOACAf//AHcEOvx8/QMBxv/8/fP+3QDAA6//6ACj/3IAeP4h/x//vP+P/wkBRP+H/S/+LAGI/pYALQAP/7b/0//q/+X/XgHI/3oAeP+fAOEAoP9cAGQAZwBlACsAawBJADAAPgBnAAkAqAB2/38Ai/8EAKr/hf+j/7L/mP/h/+7/lv+K/6//tv8pAFz/jQAcAHP/GADc/3P/JAB5/6kAF/9P//f/X//y/xkAxf8oAHEA4/9AAOj/sgAxACgAJwCjAL3/WQDY/x4AXwASAAwAbwAIADYAzv8pAFYALAAtAEMAMgCLAEUARADH//AAsP8zAEUAPQBwAOr/PgAqAFQAy/86AMf/GABRAIb/WwD4/wQA9f9EAL//9/8WAD0A5P8AAGIAMQAkAH4AjwJX+wED5v6MANUAw//F/68ADwE6/8T/0QCpAAoA8v9LAK0AKADT/x0ABgB3AGsAGwA1AAYAJQAJAAAAGADz/zUA4/8nAAYAHwBfAEYA/P9IAF0AFABcAFcAWwA3AGMALwBTAD8AVgAWACQAdQBFAEAATwBNAB8ARgBHAC4AKQA/ADsANgAlADsANgA/AGIADwBjAB4AUgA0ADoATgArAAkAMQD1/1UAEgBaAPP/MABBAFIAiAAfAIQATQBSACsAbgD9/1sAQAAkAHgA8P96AE0AOwBMAFoAVQBUAEkASwBpAGQAYQBlAGwATwBRAGIAVACDAEQAXABEAFEATQA7ADEAOABwAEwAFwBoADAAZABPAEEAUgBJAFUAZgAhAFsATABbAFQAUABOAFEAUQBtAH8AaABjAG0AYABqAEsAdQBtAIMASgB9AGYAQQBtAEwAZgBWAGkAZABPAD8AegGMAJ4BIv7qABwAzAHa/2r/of4oAcH+VwDA/z0BdQHcAPz/zgAiAJ4AYABfAJoA0QBxAE0A/f8GAEsAowAeALEA0ABEANkAegBvAOIAfwB5AGYAsQCfAJsAqACNAI8AmgCTAJ4AkgCbAIgAqAB/AJMAgwBiAIEAXQCAAJEAaACEAHkAggCBAH4AZQCjAIsAhQB8AGcAlgCTAKEAnwB8AKEApQChAIgAuwCQALoAjgCdALwAoACtAKkApgCMAMUAlQCQALcAugDWALYApwCgAK8AlACXAIsApACwABgBKgCvAJwAgABeAEMBPAAtAUgAuAB3AKUAywCkAAgByACjAMgAewC5AH8ArwCKAKQAuQCmAMkAsQB2AJsA4gBRAIEA+wCxAM0AjQC4AG4AsQCuAOsAAQG2ALoAsgDDAIMAjQAgARoB0ABcABIBXwA6AIQAHAHnAKwAggDWANEAAABIAOwAAwEGAb8AlwBZABIB7QCZAKAAXgB5AJ4AlgBfAKkAlAC9ALYAsQCfAKcAnwCTAL4AogC4AHgAiABuAGkA2AB8ALEAXwCdAMwAwgCLAHcAsQCuAHYAjACFAKQAtgClAIIAiACAAIsAhACHAHEAiQCNAGIAbwBxAGcAdgB3AHMAegBoAF0AhQB6AH0AkwBoAHoArACjAGgAhACGAG8AjQBMAIQAfwCSAIAAcwCNAJUAigBqAHoAaAC2AIcAbwB+AMMAdwCnAFMAlQDcAFEAjAB0AEYAdwCQAFsAUQDKAKQAnACQAGwAswBNAG4AmwCzAGwAdgB8AJAAUQB0AFYAdAB/AI8AkwBgAGgAXwBNAGgAYQB3AGwAVQBGAEkAUQBGAEgARgBRAFcAVwBVAFYATwBYAEoAUQBlAFYAewBIAG4AQQB0AFEAQwA9AFsAPgBMACsAVQA6AEQAVABEAGQAUQBNAEYAZABEAEgASAA8AD4AOQA3ADEAOwA7ADAASQAxAD4AVQAgAEsASAA/AEIATABCADwAPABMAD4ANgBWAD4ASwBKADQAQQA2AFEAMQA/ADgAPgBBAD8ASABRAD8AUAA3AFgASwA8AC0ASAA7ADIARgBAADYARgAyAC4APgAzACMALQA5ACAAGwAoACgALAAeACUALwBCAC8ALQAyACwAOAAxACUARQASACsAMQAtAC0A//8sABgACQA1AAQAFwATAPv/EAApABYALgAlADIAGQAPACMAFwAgAAcAAgAgACEAIAD+/zYAEQAQACkAHgAAAO7/FgAPAOr//P/8/+z/5P/6//X/6f/w/w0A2v/m/wsA8P/O/7n/AADi/9z/DADk/+3/+//G/7v/fP+jAGEAAACh/+T/zP8q/04AoP8+AP3/qP8AAL3/vv9g/wAA1v+E/9P/3//k/9//kv8RAJr/0/+z/9T/1f+X/77/tP/Q/9L/pv+9/7H/qv+S/7P/zf+q/8n/sv+o/6v/qP+1/5X/nv/A/87/j//A/5v/x/+q/6v/rf++/6P/of+6/6//p/+l/63/uf+//57/s/+z/5n/xv+q/6H/pP+f/7H/rP+P/4X/x/+j/5z/of+n/5j/of+T/6L/of+5/5b/mf+P/7r/qf+y/4//pP+s/5X/qP+T/7H/qv+h/53/qf+S/6H/vf+3/5L/h/+a/4v/lf/U/7f/fv+R/3r/rP+i/5n/if+k/6D/nv+M/4//mf+o/4z/tv9+/5v/h/+S/6T/of+S/4//nf+H/4z/jv+F/53/hv+S/5H/nP9v/4T/mv9//5v/mv+P/7H/jf+J/5H/k/+V/4T/iv+O/4X/j/9x/47/g/9l/4P/gP9y/3r/g/9z/4H/af9o/5T/gf95/4P/cf+I/3r/df9z/4L/gP+H/3H/fP+B/3b/cv+P/2H/cf9w/4r/g/9x/2n/eP+H/1b/af9u/2D/kf9r/4v/Z/+Z/3D/uf9p/37/bf86/3//gf94/5H/Vv+E/5T/hP9x/5f/f/+Z/3v/gP9z/4H/hv96/4n/k/9+/5L/g/+B/2j/pP+G/47/ff9e/4j/nv9z/6T/dP+E/0z/g/+B/4T/Zv+E/2//d/94/2X/fP+J/5H/dv+X/3v/b/94/5z/q/+E/1D/k/9o/2b/XP9z/4D/i/96/3H/kf92/3j/g/9z/4X/e/95/3f/c/+F/4b/lP97/5f/lv9p/6H/hv+C/43/e/98/4D/hP9z/2r/ff9t/3b/hv9u/4H/b/+E/2r/hP+B/4z/hP+M/2z/d/98/2v/jv+F/3P/hf+B/27/hf+L/4z/f/+E/4r/f/+O/3j/d/94/3n/kP9+/3T/cf+E/4r/l/91/4f/bP93/3X/ef9l/3v/jf9v/4n/c/+M/13/eP+A/4v/hf97/3H/eP9w/2z/Z/9n/3n/cf9q/2T/ef92/4f/cP9z/2z/d/9y/2z/av98/27/ev91/4P/ff+K/2z/kP98/37/e/+Q/3j/eP+J/4n/e/+Q/3L/eP+E/4D/eP+A/3r/gf9x/3f/ef92/3H/cv9u/3b/av9r/3X/cv9j/27/dv9t/1n/fP9m/3b/dP95/2P/e/9g/2z/c/9q/2n/f/9u/3D/af9y/3L/ff9i/3P/bP90/3H/bv9y/3P/af+E/2T/c/9q/2T/bf9k/2L/fP90/2v/TP+Y/1b/hP9E/6D/kv8n/3j/Wv9x/z3/iP+T/1//aP9e/5r/LP+I/2//h/9v/2D/U/9h/4T/VP9j/2L/dv82/2P/Zv9x/zr/Zf97/2H/ef+A/3H/Zf9//2P/eP9L/2j/Wv9n/2D/Zv92/2r/Z/95/3L/af9V/3H/av9y/1f/ef93/33/aP98/3P/hf91/3T/gP9p/3v/Zv9y/2j/b/91/27/eP9o/4b/Uv94/33/ZP9w/2j/dP9y/33/f/97/3r/gf92/3j/ef91/4D/fv98/4L/h/+E/4X/g/96/4P/AP///iAAov+k/xf/Uv/3/9D/Ff/Z/8T/Tf+L/3v/d/95/0L/gP+L/23/dv+T/2n/df97/0v/eP+D/5n/u/+k/4f/e/89/5v/l/+Y/2v/Wv99/2P/aP95/5b/tP+k/3j/ev+M/3//h/+M/4T/mv+J/4b/cv98/5D/df9l/2//av+F/5z/kP+k/5P/nf+D/4n/gf+f/4b/kv+E/2v/gf+c/2//ev+H/4P/iv+L/4j/gv+S/3r/h/9x/3v/ef90/2v/jv+V/4X/ev9x/5r/fP94/43/gf+K/4L/fv+Q/3f/fv96/3v/e/+T/4f/g/+Q/4b/iv95/33/hP+A/4H/iP+M/5L/mf+O/5D/kP+M/4f/jf+R/4n/iv+O/43/nf+Q/5H/jv+J/57/l/+I/5r/nv+P/5D/ov94/53/gv+a/4//j/+j/5X/if+s/4n/nf+U/43/ov+d/3r/nf+E/5b/hP+d/4r/lf+R/4H/iv+U/5//jP+d/47/lf+b/4z/k/+U/5z/i/+Z/57/mf+Q/5T/kP+Y/5P/lf+Z/5T/mf+Q/43/k/+N/5n/lP+L/6P/j/+S/4z/mf+N/5b/mP+N/5X/nv+S/5z/kv+X/5v/l/+Q/5f/l/+V/5D/kP+W/5n/mf+Z/6H/mf+U/5n/mf+Z/5X/kP+L/5T/kf+b/5j/k/+e/5r/l/+f/5v/mv+f/6H/oP+e/5n/mv+Y/6D/lv+Y/5z/of+b/5n/oP+c/5b/mf+X/6X/nP+g/5z/lv+d/5z/of+Q/57/mf+U/6D/lv+a/5n/pv+c/5z/of+m/5z/of+g/6T/of+Y/6T/oP+b/6D/oP+X/6P/mv+c/5f/l/+V/5r/nf+X/5P/l/+g/5v/mv+e/5b/l/+b/6L/p/+e/5T/mf+g/5z/nf+k/5f/nP+k/53/nP+i/5T/nf+a/5X/j/+Y/5j/mv+Y/5z/l/+Z/5v/nf+a/6L/m/+n/5X/mP+X/5r/lP+Z/5v/nf+f/53/lf+e/6D/nP+j/5n/nP+d/6D/l/+a/5z/mf+o/57/k/+W/5n/oP+W/5z/ov+c/6P/n/+l/6b/pv+k/6b/qf+k/6j/pv+k/5v/mv+h/57/m/+i/6L/pf+h/6z/o/+p/6b/qv+l/7L/pv+n/6r/ov+m/6b/ov+l/6j/q/+p/6j/qf+u/7X/rf+0/7P/vP+5/7j/u/+3/7f/u/+4/7v/tv+2/7v/wf+z/6n/s//F/7T/t//F/8D/tf++/7j/wP/G/8v/w//G/8L/xv+9/8b/y//A/7//xv/I/8v/xv/F/8X/x//N/83/0P/N/9H/zf/O/8v/y//P/8//y//O/8v/0P/L/9T/y//R/9v/wv/P/9f/zf/Y/9H/3P/W/9T/1//X/9b/3P/b/9r/2f/Z/9f/2f/U/9z/2v/X/9r/3P/c/9z/4f/a/+D/3v/b/+D/3v/g/+T/3v/g/9//5P/a/+H/3v/k/93/4f/d/+P/5P/e/+H/4v/m/+D/4v/j/+P/4v/m/+f/3v/o/+P/6P/k/+f/7P/n/+j/6//s//H/6v/t//D/7f/s/+z/7//0//T/8P/w//T/8P/x//D/8f/x//L/9P/w//D/7//w/+//8v/z//P/7v/u/+n/6f/u//X/9v/y//L/+f/0//z/9P/y//X/8v/z/+//8f/4//X/8v/2//j/+P/z//T/9f/2//P/8f/3//r//f/9//z/+v/7//z/+v/9//3//v/9//z/AAD//wAA+/8BAAUAAQAAAP7//f/9//r/+/8BAPz/BAAAAAIABQAEAP//AwADAAEACAAHAAIAAgACAAIABAADAAgACQAIAAcABgAJAA0ADQANAA0ADQATAAgADwAPABIADgAUABEAFQAVABYAGgAaABgAHQAcABgAHgAaABwAHgAcAB8AHAAcAB4AIQAdACAAIAAjACIAIwAnACYAJAAlACcAJwAoACgAKAAqACgAKAAnACgAJgAqACkAKAArACkAKgAqACwAMAArAC0AKwAuAC8ALgAxAC8ALgAwACsALQA0ADAALgApACsAOwAvADYAMQA3ADYANgA3ADsAOgA7ADwAPAA5ADcANwA2ADYAOQA5ADcANwA2ADcALQA8AD0ASAA8AD0APAA2ADEAMAA1ADUAOQA4ADgAOgA6ADkAOgA4ADsAOQA7ADoAOgA6ADkAPgA/AIkA/f83ACUAUwA+AB0ANgA2AEAALAA/ADIAUQAvAEEAQABHADgARABCAD0ANwA8ADoANwA5ADgAPwA5ADwAOwA8AD0AOwA7ADkAQwA7ADwAPwBBAD0APwA9AEIAOQA/AD4AOwA8AD0APwA9ADoAOQA7ADkAOwA3ADoAOgA5ADYAOgA3ADkAOAA2ADoAPAA3ADcAOAA2ADkAOAA2ADUANAA4ADMANQA2ADUANAA0ADIAMgAyADMAMQAxADAAMQAwADIAMgAwADAALwAxAC4ALwAtAC4ALgAsAC4ALQAvACwALQAuAC0AKwAsAC4ALAAsACoAKgAsACoAKQApACYAKAAoACkAJwAoACcAKQApACYAKAAoACcAKAAnACYAKAApACUAJwAmACYAJgAmACUAJQAlACEAJgAiACQAJQAlACIAIQAjACAAIwAhACMAIQAjACMAIwAgACIAHwAhACAAHgAgACEAIAAfACAAIQAgACAAIAAgAB8AIAAeAB4AHgAfACAAHwAeAB0AHgAdABwAHAAcABsAGgAbABoAHQAbABoAGQAZABsAGQAbABoAFwAZABgAGQAXABcAGAAZABcAFwAXABcAFgAVABgAFQAWABYAFgAXABUAFQAVABUAFAAUABMAFAATABMAFAATABQAEgASABEAEQAQABAAEAARABEAEAAQABAADwAPAA8ADwAPAA4ADgAOAA0ADQANAA0ADQANAAwADQAMAAwADAANAAsACwAMAAoACwAKAAwACAALAAoACgAJAAkACgAJAAkACQAJAAgACAAIAAgABwAHAAcABwAGAAYABgAGAAUABQAFAAUABQAEAAQABAAEAAQAAwADAAMAAwADAAMAAgACAAIAAgABAAEAAQABAAEAAAAAAAAAAAA="


class SoundEffectsManager:
    """
    Генератор та програвач WAV-звуків і фонової музики для гри «Козацька Усівка».
    Усі аудіофайли зберігаються та завантажуються з папки sound/.
    """

    SOUND_DIR = "sound"
    master_volume: float = 0.85
    sfx_volume: float = 0.85
    music_volume: float = 0.35
    music_enabled: bool = True
    _bg_music_audio = None
    _bg_music_path: str | None = None

    @classmethod
    def _sound_file(cls, filename: str) -> str:
        os.makedirs(cls.SOUND_DIR, exist_ok=True)
        base = os.path.basename(filename)
        return os.path.join(cls.SOUND_DIR, base)

    @classmethod
    def _effective_sfx_gain(cls, local_scale: float = 1.0) -> float:
        return max(0.0, min(1.5, cls.master_volume * cls.sfx_volume * local_scale))

    @classmethod
    def _effective_music_gain(cls) -> float:
        if not cls.music_enabled:
            return 0.0
        return max(0.0, min(1.0, cls.master_volume * cls.music_volume))

    @classmethod
    def _write_wav(cls, filename: str, samples: list[float], sample_rate: int = 22050, overwrite: bool = True) -> str | None:
        target_path = cls._sound_file(filename)
        if os.path.exists(target_path) and not overwrite:
            return target_path
        try:
            with wave.open(target_path, "w") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                frames = bytearray()
                for s in samples:
                    clamped = max(-0.95, min(0.95, s))
                    frames.extend(struct.pack("<h", int(clamped * 32767)))
                wf.writeframes(bytes(frames))
            return target_path
        except Exception:
            return None

    @classmethod
    def _play_wav(cls, wav_path: str | None, volume_mult: float = 1.0) -> None:
        if not wav_path:
            return
        gain = cls._effective_sfx_gain(volume_mult)
        if gain <= 0.005:
            return
        play_target = wav_path
        if abs(gain - 0.72) > 0.04:
            try:
                with wave.open(wav_path, "rb") as rf:
                    n_ch = rf.getnchannels()
                    sw = rf.getsampwidth()
                    fr = rf.getframerate()
                    raw = rf.readframes(rf.getnframes())
                if sw == 2:
                    scaled = bytearray()
                    for (val,) in struct.iter_unpack("<h", raw):
                        nv = int(max(-32767, min(32767, val * gain)))
                        scaled.extend(struct.pack("<h", nv))
                    scaled_path = cls._sound_file(os.path.basename(wav_path).replace(".wav", "_vol.wav"))
                    with wave.open(scaled_path, "wb") as wf:
                        wf.setnchannels(n_ch)
                        wf.setsampwidth(sw)
                        wf.setframerate(fr)
                        wf.writeframes(bytes(scaled))
                    play_target = scaled_path
            except Exception:
                play_target = wav_path

        try:
            import winsound
            winsound.PlaySound(play_target, winsound.SND_FILENAME | winsound.SND_ASYNC)
            return
        except Exception:
            pass
        try:
            from ursina import Audio
            a = Audio(play_target, autoplay=False, loop=False)
            a.volume = min(1.0, gain)
            a.play()
        except Exception:
            pass

    @classmethod
    def set_volumes(
        cls,
        master: float | None = None,
        sfx: float | None = None,
        music: float | None = None,
        music_enabled: bool | None = None,
    ) -> None:
        if master is not None:
            cls.master_volume = max(0.0, min(1.0, float(master)))
        if sfx is not None:
            cls.sfx_volume = max(0.0, min(1.0, float(sfx)))
        if music is not None:
            cls.music_volume = max(0.0, min(1.0, float(music)))
        if music_enabled is not None:
            cls.music_enabled = bool(music_enabled)
        cls.sync_background_music()

    @classmethod
    def _build_background_music_wav(cls) -> str | None:
        target_path = cls._sound_file("sfx_background_music.wav")
        if os.path.exists(target_path):
            return target_path
        sr = 22050
        dur = 8.0
        n = int(sr * dur)
        notes = [
            (0.0, 1.0, 146.83),
            (1.0, 1.0, 174.61),
            (2.0, 1.0, 220.00),
            (3.0, 1.0, 196.00),
            (4.0, 1.0, 174.61),
            (5.0, 1.0, 146.83),
            (6.0, 2.0, 130.81),
        ]
        samples = [0.0] * n
        for i in range(n):
            t = i / sr
            val = 0.14 * math.sin(2.0 * math.pi * 73.42 * t)
            for t0, w, hz in notes:
                dt = t - t0
                if 0.0 <= dt <= w:
                    p = dt / w
                    env = min(1.0, p / 0.12) * max(0.0, 1.0 - max(0.0, (p - 0.65) / 0.35))
                    tone = (
                        0.65 * math.sin(2.0 * math.pi * hz * dt)
                        + 0.25 * math.sin(2.0 * math.pi * (hz * 2.0) * dt)
                        + 0.10 * math.sin(2.0 * math.pi * (hz * 3.0) * dt)
                    )
                    val += 0.28 * env * tone
            samples[i] = val
        return cls._write_wav("sfx_background_music.wav", samples, sr, overwrite=False)

    @classmethod
    def _resolve_pidmanula_track(cls) -> str | None:
        base_dir = os.path.abspath(os.getcwd())
        for filename in ("Pidmanula.wav", "Pidmanula.ogg"):
            for rel in (
                f"sound/{filename}",
                filename,
                f"assets/sound/{filename}",
                f"assets/music/{filename}",
            ):
                full_path = os.path.join(base_dir, rel.replace("/", os.sep))
                if os.path.isfile(full_path):
                    return rel
        return None

    @classmethod
    def _stop_pidmanula_player(cls) -> None:
        player = getattr(cls, "_bg_music_audio", None)
        if player is not None:
            try:
                if hasattr(player, "stop"):
                    player.stop()
            except Exception:
                pass
            try:
                player.loop = False
                player.volume = 0
            except Exception:
                pass
            try:
                from ursina import destroy
                destroy(player)
            except Exception:
                try:
                    player.enabled = False
                except Exception:
                    pass
        cls._bg_music_audio = None

    @classmethod
    def sync_background_music(cls) -> None:
        try:
            from ursina import Audio

            track_path = cls._resolve_pidmanula_track()
            if not track_path:
                if not getattr(cls, "_pidmanula_missing_logged", False):
                    cls._pidmanula_missing_logged = True
                    print("[BGM] Не знайдено sound/Pidmanula.wav або sound/Pidmanula.ogg")
                return

            target_vol = cls._effective_music_gain()
            should_play = bool(cls.music_enabled and target_vol > 0.005)

            if not should_play:
                cls._stop_pidmanula_player()
                return

            if getattr(cls, "_bg_music_path", None) != track_path:
                cls._stop_pidmanula_player()
                cls._bg_music_path = track_path

            player = getattr(cls, "_bg_music_audio", None)
            if player is None:
                player = Audio(
                    track_path,
                    loop=True,
                    autoplay=True,
                    volume=target_vol,
                    pitch=1.0,
                )
                if getattr(player, "clip", None) is None:
                    if not getattr(cls, "_pidmanula_load_failed_logged", False):
                        cls._pidmanula_load_failed_logged = True
                        print(f"[BGM] Не вдалося завантажити кліп: {track_path}")
                    return
                cls._bg_music_audio = player
            else:
                player.loop = True
                player.pitch = 1.0
                player.volume = target_vol
                if not getattr(player, "playing", False):
                    player.play()
        except Exception as exc:
            print(f"[BGM] Помилка синхронізації фонової музики: {exc}")
    def _biquad_bandpass(samples: list[float], sr: int, center_hz: float, q: float = 4.5) -> list[float]:
        w0 = 2.0 * math.pi * center_hz / sr
        alpha = math.sin(w0) / (2.0 * q)
        b0 = alpha
        b1 = 0.0
        b2 = -alpha
        a0 = 1.0 + alpha
        a1 = -2.0 * math.cos(w0)
        a2 = 1.0 - alpha

        nb0, nb1, nb2 = b0 / a0, b1 / a0, b2 / a0
        na1, na2 = a1 / a0, a2 / a0

        out = [0.0] * len(samples)
        x1 = x2 = y1 = y2 = 0.0
        for i, x in enumerate(samples):
            y = nb0 * x + nb1 * x1 + nb2 * x2 - na1 * y1 - na2 * y2
            x2, x1 = x1, x
            y2, y1 = y1, y
            out[i] = y
        return out

    @classmethod
    def play_chicken_cluck(cls) -> None:
        sr = 22050
        dur = 2.65
        n_samples = int(sr * dur)
        rng = random.Random(717)

        syllables = [
            (0.03, 0.095, 315.0, 355.0, 0.85),
            (0.15, 0.095, 325.0, 365.0, 0.88),
            (0.27, 0.095, 335.0, 375.0, 0.90),
            (0.39, 0.095, 342.0, 382.0, 0.92),
            (0.51, 0.095, 350.0, 392.0, 0.94),
            (0.63, 0.095, 360.0, 405.0, 0.96),
            (0.75, 0.105, 378.0, 435.0, 1.00),
            (0.88, 0.230, 445.0, 365.0, 1.08),
            (1.38, 0.095, 325.0, 365.0, 0.85),
            (1.50, 0.095, 335.0, 375.0, 0.88),
            (1.62, 0.095, 342.0, 382.0, 0.90),
            (1.74, 0.095, 350.0, 390.0, 0.92),
            (1.86, 0.095, 358.0, 398.0, 0.92),
            (1.98, 0.095, 366.0, 404.0, 0.90),
            (2.10, 0.190, 380.0, 330.0, 0.95),
        ]

        glottal = [0.0] * n_samples
        phase = 0.0
        for i in range(n_samples):
            t = i / sr
            active_f0 = None
            env = 0.0
            for t0, w, f_start, f_end, gain in syllables:
                dt = t - t0
                if 0.0 <= dt <= w:
                    p = dt / w
                    active_f0 = f_start + (f_end - f_start) * p
                    attack = min(1.0, p / 0.12)
                    decay = (1.0 - max(0.0, (p - 0.55) / 0.45)) ** 1.3
                    env = gain * attack * decay
                    break
            if active_f0 is not None:
                phase = (phase + active_f0 / sr) % 1.0
                pulse = (1.0 - phase) ** 1.8 - 0.35
                breath = 0.12 * rng.uniform(-1.0, 1.0)
                glottal[i] = env * (pulse + breath)

        f1 = cls._biquad_bandpass(glottal, sr, 680.0, q=3.2)
        f2 = cls._biquad_bandpass(glottal, sr, 1450.0, q=3.8)
        mixed = [1.85 * f1[i] + 1.15 * f2[i] + 0.25 * glottal[i] for i in range(n_samples)]
        cls._play_wav(cls._write_wav("sfx_chicken_cluck_v44.wav", mixed, sr, overwrite=True))

    @classmethod
    def play_cow_moo(cls) -> None:
        sr = 22050
        dur = 2.65
        n_samples = int(sr * dur)
        rng = random.Random(828)

        moos = [
            (0.05, 1.18, 124.0, 102.0, 1.00),
            (1.36, 1.08, 120.0, 96.0, 0.96),
        ]

        glottal = [0.0] * n_samples
        phase = 0.0
        for i in range(n_samples):
            t = i / sr
            active_f0 = None
            env = 0.0
            for t0, w, f_start, f_end, gain in moos:
                dt = t - t0
                if 0.0 <= dt <= w:
                    p = dt / w
                    attack = min(1.0, p / 0.16)
                    release = (1.0 - max(0.0, (p - 0.50) / 0.50)) ** 1.35
                    env = gain * attack * release
                    vib = 1.6 * math.sin(2.0 * math.pi * 5.0 * dt)
                    active_f0 = max(75.0, f_start + (f_end - f_start) * (p ** 1.25) + vib)
                    break
            if active_f0 is not None:
                phase = (phase + active_f0 / sr) % 1.0
                pulse = (1.0 - phase) ** 2.2 - 0.32
                breath = 0.08 * rng.uniform(-1.0, 1.0)
                glottal[i] = env * (pulse + breath)

        f1 = cls._biquad_bandpass(glottal, sr, 360.0, q=3.0)
        f2 = cls._biquad_bandpass(glottal, sr, 760.0, q=3.5)
        mixed = [2.2 * f1[i] + 1.05 * f2[i] + 0.25 * glottal[i] for i in range(n_samples)]
        cls._play_wav(cls._write_wav("sfx_cow_moo_v44.wav", mixed, sr, overwrite=True))

    @classmethod
    def play_fish_splash(cls) -> None:
        sr = 22050
        dur = 1.25
        rng = random.Random(404)
        samples = []
        lp = 0.0
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-t * 3.2) * min(1.0, t / 0.03)
            white = rng.uniform(-1.0, 1.0)
            lp = 0.82 * lp + 0.18 * white
            bubble = 0.25 * math.exp(-((t - 0.18) ** 2) / 0.008) * math.sin(2.0 * math.pi * (420.0 + t * 650.0) * t)
            samples.append(0.85 * env * lp + bubble)
        cls._play_wav(cls._write_wav("sfx_fish_splash.wav", samples, sr, overwrite=False))

    @classmethod
    def play_wolf_howl(cls) -> None:
        sr = 22050
        dur = 1.55
        n = int(sr * dur)
        rng = random.Random(901)
        glottal = [0.0] * n
        phase = 0.0
        for i in range(n):
            t = i / sr
            p = t / dur
            attack = min(1.0, p / 0.18)
            release = (1.0 - max(0.0, (p - 0.55) / 0.45)) ** 1.4
            env = attack * release
            f0 = 240.0 + 210.0 * math.sin(min(1.0, p * 1.35) * (math.pi * 0.5)) + 9.0 * math.sin(2.0 * math.pi * 6.5 * t)
            phase = (phase + f0 / sr) % 1.0
            saw = 2.0 * phase - 1.0
            breath = 0.09 * rng.uniform(-1.0, 1.0)
            glottal[i] = env * (0.75 * saw + breath)
        f1 = cls._biquad_bandpass(glottal, sr, 480.0, q=2.6)
        f2 = cls._biquad_bandpass(glottal, sr, 960.0, q=3.2)
        mixed = [1.9 * f1[i] + 1.1 * f2[i] + 0.2 * glottal[i] for i in range(n)]
        cls._play_wav(cls._write_wav("sfx_wolf_howl.wav", mixed, sr, overwrite=False))

    @classmethod
    def play_wolf_bite(cls) -> None:
        sr = 22050
        dur = 0.65
        n = int(sr * dur)
        rng = random.Random(902)
        samples = [0.0] * n
        phase = 0.0
        for i in range(n):
            t = i / sr
            growl_env = min(1.0, t / 0.05) * math.exp(-max(0.0, t - 0.12) * 4.5)
            f0 = 92.0 + 18.0 * math.sin(2.0 * math.pi * 19.0 * t)
            phase = (phase + f0 / sr) % 1.0
            growl = growl_env * (0.65 * (2.0 * phase - 1.0) + 0.35 * rng.uniform(-1.0, 1.0))
            snap1 = 0.9 * math.exp(-((t - 0.06) ** 2) / 0.00025) * rng.uniform(-1.0, 1.0)
            snap2 = 0.85 * math.exp(-((t - 0.22) ** 2) / 0.00028) * rng.uniform(-1.0, 1.0)
            samples[i] = 0.75 * growl + snap1 + snap2
        bp = cls._biquad_bandpass(samples, sr, 520.0, q=2.2)
        mixed = [0.65 * samples[i] + 1.25 * bp[i] for i in range(n)]
        cls._play_wav(cls._write_wav("sfx_wolf_bite.wav", mixed, sr, overwrite=False))

    @classmethod
    def play_fox_yelp(cls) -> None:
        sr = 22050
        dur = 0.42
        n = int(sr * dur)
        rng = random.Random(903)
        samples = [0.0] * n
        phase = 0.0
        for i in range(n):
            t = i / sr
            p = t / dur
            env = min(1.0, p / 0.08) * ((1.0 - p) ** 1.6)
            freq = 980.0 - 360.0 * p + 45.0 * math.sin(2.0 * math.pi * 24.0 * t)
            phase = (phase + freq / sr) % 1.0
            tone = math.sin(2.0 * math.pi * phase) + 0.35 * math.sin(4.0 * math.pi * phase)
            noise = 0.16 * rng.uniform(-1.0, 1.0)
            samples[i] = 0.85 * env * (tone + noise)
        cls._play_wav(cls._write_wav("sfx_fox_yelp.wav", samples, sr, overwrite=False))

    @classmethod
    def play_hare_squeak(cls) -> None:
        sr = 22050
        dur = 0.34
        n = int(sr * dur)
        rng = random.Random(904)
        samples = [0.0] * n
        phase = 0.0
        for i in range(n):
            t = i / sr
            p = t / dur
            env = min(1.0, p / 0.10) * ((1.0 - p) ** 1.5)
            freq = 640.0 + 180.0 * math.sin(2.0 * math.pi * 12.0 * t)
            phase = (phase + freq / sr) % 1.0
            samples[i] = 0.72 * env * (math.sin(2.0 * math.pi * phase) + 0.12 * rng.uniform(-1.0, 1.0))
        cls._play_wav(cls._write_wav("sfx_hare_squeak.wav", samples, sr, overwrite=False))

    @classmethod
    def play_bandit_approaching_steps(cls) -> None:
        sr = 22050
        dur = 1.15
        n = int(sr * dur)
        rng = random.Random(905)
        samples = [0.0] * n
        step_times = [0.08, 0.34, 0.60, 0.86]
        for i in range(n):
            t = i / sr
            acc = 0.0
            for idx, st in enumerate(step_times):
                dt = t - st
                if 0.0 <= dt <= 0.16:
                    prox = 0.45 + 0.55 * (idx / max(1, len(step_times) - 1))
                    imp = math.exp(-dt * 28.0) * rng.uniform(-1.0, 1.0)
                    acc += prox * imp
            samples[i] = acc
        low_steps = cls._biquad_bandpass(samples, sr, 190.0, q=1.8)
        mixed = [0.45 * samples[i] + 1.55 * low_steps[i] for i in range(n)]
        cls._play_wav(cls._write_wav("sfx_bandit_steps.wav", mixed, sr, overwrite=False))

    @classmethod
    def play_bandit_face_punch(cls) -> None:
        sr = 22050
        dur = 0.28
        n = int(sr * dur)
        rng = random.Random(906)
        samples = [0.0] * n
        for i in range(n):
            t = i / sr
            thud = 0.95 * math.exp(-t * 24.0) * math.sin(2.0 * math.pi * (135.0 * math.exp(-t * 8.0)) * t)
            slap = 0.70 * math.exp(-t * 36.0) * rng.uniform(-1.0, 1.0)
            samples[i] = thud + slap
        punch_band = cls._biquad_bandpass(samples, sr, 260.0, q=1.6)
        mixed = [0.75 * samples[i] + 1.15 * punch_band[i] for i in range(n)]
        cls._play_wav(cls._write_wav("sfx_face_punch.wav", mixed, sr, overwrite=False))

    @classmethod
    def play_player_grunt_u(cls) -> None:
        sr = 22050
        dur = 0.30
        n = int(sr * dur)
        samples = [0.0] * n
        phase = 0.0
        for i in range(n):
            t = i / sr
            p = t / dur
            env = min(1.0, p / 0.14) * ((1.0 - p) ** 1.4)
            freq = 165.0 - 35.0 * p
            phase = (phase + freq / sr) % 1.0
            samples[i] = 0.65 * env * math.sin(2.0 * math.pi * phase)
        muffled = cls._biquad_bandpass(samples, sr, 320.0, q=2.5)
        mixed = [0.7 * muffled[i] + 0.25 * samples[i] for i in range(n)]
        cls._play_wav(cls._write_wav("sfx_player_grunt_u.wav", mixed, sr, overwrite=False))

    @classmethod
    def _ensure_walkingsoud_wav(cls) -> str | None:
        target_path = cls._sound_file("walking_step.wav")
        if os.path.exists(target_path):
            return target_path
        src_orig = "walkingsoud.wav"
        if os.path.exists(src_orig):
            try:
                with wave.open(src_orig, "rb") as rf:
                    n_ch = rf.getnchannels()
                    sw = rf.getsampwidth()
                    fr = rf.getframerate()
                    raw = rf.readframes(rf.getnframes())
                vals = struct.unpack("<" + "h" * (len(raw) // 2), raw)
                if n_ch > 1:
                    samples = [sum(vals[i:i+n_ch]) / (n_ch * 32768.0) for i in range(0, len(vals) - (len(vals) % n_ch), n_ch)]
                else:
                    samples = [v / 32768.0 for v in vals]
                win_len = int(fr * 0.45)
                stride = int(fr * 0.05)
                best_start = 0
                best_energy = -1.0
                for s in range(0, max(1, len(samples) - win_len), stride):
                    chunk = samples[s:s+win_len]
                    e = sum(x * x for x in chunk) / len(chunk)
                    if e > best_energy:
                        best_energy = e
                        best_start = s
                slice_s = samples[best_start:best_start + win_len]
                peak = max((abs(x) for x in slice_s), default=1e-6)
                gain = 0.82 / max(peak, 1e-4)
                out_sr = 22050
                out_n = int(out_sr * 0.42)
                out_samples = []
                for i in range(out_n):
                    t = i / out_sr
                    src_idx = min(len(slice_s) - 1, int(i * (fr / out_sr)))
                    fade = min(1.0, t / 0.01) * min(1.0, (out_n - i) / (out_sr * 0.08))
                    out_samples.append(max(-0.95, min(0.95, slice_s[src_idx] * gain * fade)))
                return cls._write_wav("walking_step.wav", out_samples, out_sr, overwrite=True)
            except Exception:
                pass
        try:
            data = base64.b64decode(WALKING_STEP_WAV_B64)
            with open(target_path, "wb") as wf:
                wf.write(data)
            return target_path
        except Exception:
            return None

    @classmethod
    def play_player_walk_step(cls) -> None:
        """Звук ходьби персонажа з walkingsoud.wav (у папці sound/)."""
        wav_path = cls._ensure_walkingsoud_wav()
        cls._play_wav(wav_path, volume_mult=0.95)

    @classmethod
    def play_player_run_step(cls) -> None:
        """Негучний звук бігу персонажа (у папці sound/)."""
        wav_path = cls._ensure_walkingsoud_wav()
        cls._play_wav(wav_path, volume_mult=0.45)
