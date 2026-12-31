from matplotlib.widgets import Slider
import serial
import matplotlib.pyplot as plt
import numpy as np
import time
 #### Optimized and less delay between the sensing and drawing
Data = False

ser = serial.Serial('COM4', 9600, timeout=1)


ListMap = {}


fig, axd = plt.subplot_mosaic(
    [['Full', 'Slice']],
    figsize=(15, 8),
    per_subplot_kw={'Full': {'projection': '3d'}}
)

axFull = axd['Full']
axSlice = axd['Slice']

axFull.set_title('3D Full Map', fontsize=14, fontweight='bold')
axFull.set_xlabel('X'); axFull.set_ylabel('Y'); axFull.set_zlabel('Z')
axFull.set_xlim([-150, 150]); axFull.set_ylim([-150, 150]); axFull.set_zlim([-150, 150])

axSlice.set_title('Transversal Cut', fontsize=14, fontweight='bold')
axSlice.set_xlabel('X'); axSlice.set_ylabel('Y')
axSlice.set_xlim([-150, 150]); axSlice.set_ylim([-150, 150]); axSlice.set_aspect('equal')
axSlider = fig.add_axes([0.15, 0.02, 0.7, 0.03])
axSlider.set_title('High', fontsize=12)

Zslider = Slider(axSlider, 'Z', -50, 150, valinit=0, valstep=5)

ScFull = axFull.scatter([], [], [], c=[], cmap='plasma', s=10, alpha=0.8)
ScSlice = axSlice.scatter([], [], c=[], cmap='plasma', s=25, alpha=1.0)
ScFull.set_clim(-90, 90)
ScSlice.set_clim(-90, 90)

Cbar = fig.colorbar(ScFull, ax=[axFull, axSlice], shrink=0.6, pad=0.1)
Cbar.set_label('elevation')


Allxs = []; Allys = []; Allzs = []; AllColors = []
SliceThickness = 15

plt.ion()


def to_cartesian(azDEG, elDEG, distance):
    if distance <= 0:
        return None, None, None
    azRAD = np.deg2rad(azDEG)
    elRAD = np.deg2rad(elDEG)
    x = distance * np.cos(elRAD) * np.cos(azRAD)
    y = distance * np.cos(elRAD) * np.sin(azRAD)
    z = distance * np.sin(elRAD)
    return x, y, z

def UpdtSlice(val):
    Zobject = val
    mask = np.abs(np.array(Allzs) - Zobject) < SliceThickness

    if np.any(mask):
        xsCut = np.array(Allxs)[mask]
        ysCut = np.array(Allys)[mask]
        ColorCut = np.array(AllColors)[mask]

        ScSlice.set_offsets(np.c_[xsCut, ysCut])
        ScSlice.set_array(ColorCut)
    else:
        ScSlice.set_offsets(np.empty((0, 2)))
        ScSlice.set_array([])

    fig.canvas.draw_idle()

def Update (AngChor, x, y, z, color):
    if AngChor in ListMap:
        i = ListMap[AngChor]
        Allxs[i] = x
        Allys[i] = y
        Allzs[i] = z
        AllColors[i] = color
    else:
        ListMap[AngChor] = len(Allxs)
        Allxs.append(x)
        Allys.append(y)
        Allzs.append(z)
        AllColors.append(color)


Zslider.on_changed(UpdtSlice)
print("Waiting data...")

try:
    while True:
        Data = False
        Start = time.monotonic()

        while ser.in_waiting > 0 and time.monotonic() - Start < 0.2:
            raw = ser.readline().decode('utf-8', errors='ignore').strip()

            if "Azimut:" in raw and "Elevation:" in raw and "distance:" in raw and "Second distance:" in raw:
                try:
                    argument = raw.split('|')
                    azimut = int(argument[0].split(':')[1].strip())
                    elevation = int(argument[1].split(':')[1].strip())
                    dist1 = float(argument[2].split(':')[1].strip())
                    dist2 = float(argument[3].split(':')[1].strip())

                    azimut2 = (azimut + 180) % 360
                    elevation2 = -elevation

                    if dist1 > 0:
                        x, y, z = to_cartesian(azimut, elevation, dist1)
                        Update((azimut, elevation), x, y, z, elevation)
                        Data = True

                    if dist2 > 0:
                        x, y, z = to_cartesian(azimut2, elevation2, dist2)
                        Update((azimut2, elevation2), x, y, z, elevation2)
                        Data = True

                except (ValueError, IndexError) as e:
                    print(f"Parse error: {e} | raw: {raw}")

        if Data:
            ScFull._offsets3d = (np.array(Allxs), np.array(Allys), np.array(Allzs))
            ScFull.set_array(np.array(AllColors))
            UpdtSlice(Zslider.val)

        plt.pause(0.01)

except KeyboardInterrupt:
    print("\nYa me cansé del Gru")
finally:
    ser.close()
