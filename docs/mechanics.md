# Mechanical design and integration

[Overview](../README.md) · [Guía del TFG](tribunal.md) · [Engineering drawings](../Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf) · [Hardware budget](../Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx) · [Wiring and setup](setup.md)

![Views from drawings 8 and 1. The profile views show the change in the position of the electronics relative to the upper deck.](media/assembly.png)

*Original and final assemblies, shown at a common scale within each row. Dimensions are width × length × height. The drawing numbers appear on the left of each view.*

## What changed between the two assemblies?

Compare the side views, with the camera on the right. In drawing 8, the Raspberry Pi sits on spacers above the upper deck. In drawing 1, the computer sits higher and the two cells are visible above it. The opposite end of the chassis carries a lower stack of electronics. The overall length increased by 1.69 mm and the height by 2.07 mm. The width stayed at 156.85 mm.

| [Drawing set](../Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf) | Width | Length | Height |
| --- | ---: | ---: | ---: |
| 8 · Original, page 10 | 156.85 mm | 268.80 mm | 103.50 mm |
| 1 · Final, page 1 | 156.85 mm | 270.49 mm | 105.57 mm |

These are reference dimensions from the drawings. The recorded hardware cost of **€569.20 including VAT** is the final assembly subtotal in [Hardware!K39](../Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx).

<p align="center"><img width="560" src="media/prototype.png" alt="The assembled vehicle with orange PETG decks, yellow wheels, onboard computer, green battery cells, breadboard and power electronics."></p>

*The working prototype at 01:51.7 in the [full recording](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4). The frame is cropped and brightened. The front is on the right.*

[Compare the CAD model with the assembled vehicle and inspect the two decks](figures.md#montaje).

## Three mechanical details to check

**Chassis.** Four geared motors attach to the lower deck. Spacers separate it from the electronics above. The upper and lower plate drawings each use two sheets. Match the plate outline on the first sheet to the hole coordinates on the second.

**Sensors.** The centre transducer faces forwards. The outboard brackets point 45° to either side. The two parts have different dimensions, so drawings 4 and 5 specify each separately. The [distance tests](results.md#ultrasonic-measurements) show how target angle affects the readings.

**Drive.** All four wheel axes are fixed. During a right turn, the left wheels drive while the right pair coast. The tyres slip laterally. The [per-wheel gains](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L322-L355) compensate for differences in forward wheel speed. The [turn trials](results.md) quantify the remaining variation in heading.

## Lectura de los planos

En las vistas de perfil, la cámara queda a la derecha. En el plano 1, la Raspberry Pi ocupa una posición más elevada que en el plano 8 y se aprecian las dos celdas sobre ella. En el extremo opuesto disminuye la altura del conjunto electrónico. Las cotas de referencia indican un aumento de 1,69 mm de longitud y 2,07 mm de altura, con la misma anchura de 156,85 mm.

Para identificar los taladros de cada placa hay que consultar las dos hojas de los planos 6 y 7. Los soportes laterales de ultrasonidos tienen cotas distintas y se definen por separado en los planos 4 y 5. El [índice de planos](tribunal.md) indica la página de cada pieza.

[Assembly specifications](Pliego_de_Condiciones.pdf) · [Control diagram](architecture.md) · [Demonstration](demo.md)
