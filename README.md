# FMCW Radar-5.8GHz

## General Overview
Some months ago, a drone intruded into my house, not once, but twice. I was scared, so I decided to build a DIY radar to detect drones near my home. P.S. the drone belongs to a neighborhood kid, but the incident made me realize how easily we and our properties are exposed.

The main objective of this project is to develop a radar capable of detecting drones flying over a small neighborhood. There are many news articles that confirm that criminals use drones to spy people and plan their attacks. With this tool, small communities can be aware of the movements a drone can make, for example intruding into a property at night. Also, this system is cheaper than any commercial radar and completely legal. As a starting point I found a similar project by Jeong and Kim (2021): https://www.mdpi.com/2079-9292/10/22/2758#sec2-electronics-10-02758 Here I found an example of a working 5.83Ghz to 5.94GHz radar. 

## Legality 
For this project to be legal, I need to follow the parameters below. More specific in here [README](/README.md).

| **Parameter**                      | **Limit**          | **What it means** |
| :--------------------------------: | :----------------: | :---------------: |
| Conducted power before the antenna | 1 W or +30dBm      | Is the power measured at the output of the power amplifier, before it reaches the antenna. |
| EIRP                               | 4 W or +36 dBm     | The power that a hypothetical isotropic antenna would have to radiate to produce the same power density as the actual system in the direction of maximum gain. |
| Spectral density                   | $≤ 200 mW/MHz$     | How much EIRP can be in every MHz of bandwidth.  |
| Conducted spectral density         | $≤ 50 mW/MHz$      | The maximum spectral density conducted over every MHZ of signal, before the antenna. |
| Minimum bandwidth                  | 500 kHz            | The transmitted signal must work at least at this bandwidth”. |
| Reduction for gain                 | $G > 6 dBi$        | The conducted power must be reduced by 1 dB for every dB of gain above 6 dBi. |
 
## How it works
What differentiates an FMCW radar, or Frequency Modulated Continuous Wave radar, from a pulsed one is that it works by continuously transmitting electromagnetic waves into the air, typically with two antennas: one transmitter and one receiver. The signal moves through space, and when an object is in its way, it reflects part of it. Consequently, the echo is delayed and weaker. The receiving antenna captures it, and we can know the distance to the object. Nevertheless, for this to work, the transmitted signal cannot have a fixed frequency, because the echo would have the same frequency at any distance. For this reason, the frequency is varied over time. Rising ramps are commonly used due to their processing simplicity. Triangular chirps, however, are composed of 2 ramps, rising and falling, and produce $n²$ possible targets, of which only $n$ are real. Some of the unreal ones have unrealistic velocities that help to discard them, but not in all cases. 



To process this information, we usually use an integrated circuit called a mixer. This device multiplies the reference chirp by the delayed one. Then, a filter removes the high frequencies, and only the difference between the two chirps remains, called the beat frequency. In the image above, we can see that the received chirp is displaced to the right because of the delay, but also upward. This vertical shift is caused by the Doppler effect. If the object moves towards the antennas, the chirp is shifted upward, and if it moves away, downward. The faster the object moves, the bigger the shift is.



Then in a computer we can apply algorithms and functions to transform this noisy signal into something more easy to understand. In my case, I'll use the Haan Windowing, to smooth the spectral leakage, and then two Fast Fourier Transforms (FFT) over a Coherent Processing Interval (CPI), which is a group of consecutive chirps. The first, FFT is applied within each chirp along the $x$ axis and gives the range. The second one is applied across the chirps in the $y$ axis, and gives the velocity. We end up with a 3D map that allow us to know how far each object is, and its velocity towards or away from the radar.



In this firsts prototypes, each of the four antenna pairs is tilted at a different elevation angles, in order to cover from 15° below the horizon to the zenith. This approach is simple and does not require phase calibration, but its angular precision is limited. Future versions will use a different antenna array, arranged as a MIMO system, to measure the angle more accurately.



#### Electronics
The basic idea is that a DAC (Digital to Analog Converter) generates a voltage ramp, which the VCO converts into a frequency ramp around 5.8 GHz, called a chirp. Then, the power divider splits this signal into two paths. One goes through the power amplifier and the RF switch, which routes it to the transmitting antenna. Meanwhile, the other goes through the LO buffer to the mixer, where it serves as the reference.
The receiving antennas pick up the reflected chirp, which is weaker, delayed, and noisy. Then, the LNA amplifies this signal and sends it to the mixer, which multiplies it by the reference chirp. After the high frequencies are filtered out, only the difference frequency remains, called the beat frequency. Finally, the op-amps amplify and filter this signal for the ADC (Analog to Digital Converter) to convert it into processable data.



Here I specify the components I'll use and the reference ones. Explaining why I decided to change some of them:

|    **Type**   | **H. Jeong & S. Kim**    | **My component**      | **Why?** |
|---------------|:----------------:|:-----------------------------:|----------|
| VCO           | HMC431LP4ETR     | HMC358MS8GE                   | Availability and +11 dBm, integrated buffer. |
| PA1           | GRF2505          | —                             | Both replaced by single PA module. |
| PA2           | HMC407MS8GE      | —                             | Both replaced by single PA module. |
| PA            | —                | 5.8 GHz High Power Linear Amp | 1W Simpler, higher power extends range. |
| LNA           | QPL9503TR7       | QPL9503TR7                    | Same and enough  NF < 1 dB. |
| Mixer         | HMC218BMS8GE     | HMC219BMS8GETR                | Similar version, 40 dB isolation, 9 dB loss. |
| Op-amp        | TLE2062          | ADA4896                       | Low noise rail to rail Op-Amp |
| Power divider | PD4859J5050S2HF  | SCN-2-65+                     | Lower loss 0.5 vs 0.7 dB |
| LO Buffer     | —                | GVA-84+                       | Compensates splitter loss, delivers +13 to +16 dBm to mixer LO port.|
| Controller    | PC (MATLAB)      | STM NUCLEO, PC (Python)       | The NUCLEO generates a 12Bit ramp, converts analog to digital 16Bit and controls the switches. |
| Antennas      | Cylindrical horn | Biquad 5.8 GHz                | Better directivity. |
| SP4T switches | —                | HMC7992LP3DE                  | Virtual MIMO sequential switching for future verzions. |

#### Antenna design

I chose the Biquad antenna because I don't need a wide bandwidth and they are easy to manufacture at home. It consist in the reflector and the double-loop, for which I used a thin copper sheet and 1.6mm wire. 



First, I wanted to familiarize with this kind of projects, so I started with an Arduino and an HC-SR04 ultrasonic sensor. Then I upgraded to an ESP32 WROOM and two HC-SR04, I also designed adjustable holders in Onshape. You can download them [here](https://cad.onshape.com/documents/22946c2de2ff62ec9e7e200f/w/714695cbcaa43d84e1a6a8b8/e/0db63b6bb4a4450c1f2c9957?renderMode=0&uiState=6ad41a46276830b495d96b97). Finally I am prototyping with a STM-NUCLEO.

## References
1. Jeong, H.; Kim, S. Educational Low-Cost C-Band FMCW Radar System Comprising Commercial Off-the-Shelf Components for Indoor Through-Wall Object Detection. Electronics 2021, 10, 2758. https://doi.org/10.3390/electronics10222758
2. Kreosan English. How to Get Free Internet Access. Boosting of Wi-Fi
   Signals. *YouTube*, 25 August 2015. https://www.youtube.com/watch?v=6odNBrwRM1k
3. Instituto Federal de Telecomunicaciones. Disposición Técnica IFT-017-2023, Equipos de Radiocomunicación que Emplean Tecnología de Espectro Disperso,
   Modulación Digital y Tecnología de Saltos de Frecuencia. https://www.ift.org.mx/sites/default/files/industria/temasrelevantes/22201/documentos/25-02-10-ift10022501-ift-017.pdf
4. Instituto Federal de Telecomunicaciones. Inventario de Bandas de Frecuencias Clasificadas como Espectro Libre, https://www.ift.org.mx/sites/default/files/contenidogeneral/espectro-radioelectrico/inventariodebandasdefrecuenciasclasificadascomoespectrolibre-mayo2025.pdf
