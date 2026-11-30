import pandas as pd
import numpy as np
from math import ceil
# Function taken from lecture by Mark Bakker 
def PointsOnCircle(r=10, N=12): #r is the radius from the point and N is the number of particles
    import numpy as np
    rv = [2 * np.pi / N * n_i for n_i in range(0,N)] # slices circle into 12 parts and gets the angle in radians
    return np.vstack((r * np.cos(rv), r * np.sin(rv))).T # goes from polar to cartesian coordinates on the circle.


def DetermineLayer(z,zmin):# the z is the depth of the well in magl (should be minus as wells are below the ground level, so this is not in RH2000)
    return (sum(z < zmin))

def RemoveDuplicates(ndarray_list):

    # Step 2: Identify unique tuples while keeping their first occurrence
    seen_tuples = set()

    # Step 2: Filter each ndarray to remove tuples that have already been seen
    filtered_ndarray_list = []

    for array in ndarray_list:
        filtered_array = []
        for item in array:
            if item not in seen_tuples:
                filtered_array.append(item)
                seen_tuples.add(item)
        filtered_ndarray_list.append(np.array(filtered_array, dtype=object))
    return filtered_ndarray_list


# From nikolas Hagfors model
def order_points(points, ind, max_dist = 1000):
    points = [ tuple(point) for point in points ] # transform array of arrays into array of points
    points_new = [ points.pop(ind) ]  # initialize a new list of points with the known first point
    pcurr      = points_new[-1]       # initialize the current point (as the known point)
    dist = 0
    while len(points)>0 and dist < max_dist:
        d      = np.linalg.norm(np.array(points)[:,2:] - np.array(pcurr)[2:], axis=1)  # distances between pcurr and all other remaining points
        ind    = d.argmin()                   # index of the closest point
        dist = d[ind]
        if dist < max_dist:
            points_new.append( points.pop(ind) )  # append the closest point to points_new
            pcurr  = points_new[-1]               # update the current point
    return points_new

def fix_idomain(T1, thickness=1, nlay=3, minimum_thickness = 0):
    for rounds in range(nlay): 
        for n in range(nlay):
            if n < nlay-1:
                thickness_idx = T1.Geol.surfaces_by_piles['Pile_1'] - T1.Geol.surfaces_bot_by_piles['Pile_1']
                idx = np.where(thickness_idx[:, n, :, :] <= minimum_thickness)
                # push the top layer down with "thickness" meters
                T1.Geol.surfaces_bot_by_piles['Pile_1'][:, n, :, :][idx] = T1.Geol.surfaces_bot_by_piles['Pile_1'][:, n, :, :][idx]-thickness
                # push the top layer down below where the botm have been pushed down
                T1.Geol.surfaces_by_piles['Pile_1'][:, n+1, :, :][idx] = T1.Geol.surfaces_by_piles['Pile_1'][:, n+1, :, :][idx]-thickness

                for prop in T1.Geol.prop_values: # because archpy structures the properties arrays with top values in the bottom
                    lay = nlay-1-n # beacuse python is zero indexed
                    # where the layer has zero thickness take the value below and assign the property this value.
                    T1.Geol.prop_values[prop][:,0,0,lay,:,:][idx] = T1.Geol.prop_values[prop][:,0,0,lay-1,:,:][idx]
            else:
                idx = T1.Geol.surfaces_by_piles['Pile_1'] - T1.Geol.surfaces_bot_by_piles['Pile_1']
                idx = np.where(idx[:, n, :, :] <= minimum_thickness)
                T1.Geol.surfaces_bot_by_piles['Pile_1'][:, n, :, :][idx] = T1.Geol.surfaces_bot_by_piles['Pile_1'][:, n, :, :][idx] - thickness
                for prop in T1.Geol.prop_values:
                    lay = nlay-1-n
                    #where the layer has zero thickness take the value below and assign the property this value.
                    T1.Geol.prop_values[prop][:, 0, 0, lay, :, :][idx] = T1.Geol.prop_values[prop][:, 0, 0, lay + 1, :, :][idx]
    return T1


def fix_nanparameters(T1,nlay):
    for prop in T1.Geol.prop_values:
        for n in range(nlay-1,0,-1): # Archpy has opposite structure with top arrays in the bottom for properties. from nlay-1 (model top layer) to second next lowest layer.
            idx = T1.Geol.prop_values[prop][:, 0, 0, n, :, :]
            idx = np.where(np.isnan(idx))
            step = n-1
            while np.isnan(T1.Geol.prop_values[prop][:, 0, 0, n, :, :][idx]).any() and step >= 0:
                T1.Geol.prop_values[prop][:, 0, 0, n, :, :][idx] = T1.Geol.prop_values[prop][:, 0, 0, step, :, :][idx]
                step-=1
                idx = np.where(np.isnan(T1.Geol.prop_values[prop][:, 0, 0, n, :, :]))
    return T1


