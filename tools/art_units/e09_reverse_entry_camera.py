"""E09.S04/IV — carry the reverse entry lens around, not through the working shoulder."""
from e04_reels import at


def clear_entry_lens(camera):
    # The cut at zero and the first unchanged key at 9.07 stay identical.
    # First arc around the moving actor; then include the receiver on the desk
    # before picking up the listener. All anchors remain on the indoor side.
    old = camera
    new = [[0,*old[0][1:]],
  [.25,3.51,-2.60,1.54,3.93,-2.45,1.27,27],
  [.57,3.24,-2.58,1.54,4.15,-2.60,1.22,26],
  [.84,3.08,-2.79,1.52,4.04,-3.02,1.16,26],
  [1.14,3.06,-3.16,1.49,4.02,-3.23,1.10,26],
  [1.50,3.18,-3.57,1.44,4.03,-3.34,1.08,26],
  [2.4,3.15,-3.66,1.45,4.055,-3.41,1.11,26],
  [3.45,3.11,-3.71,1.46,4.05,-3.53,1.085,26],
  [4.5,3.10,-3.72,1.45,4.08,-3.54,1.07,26],
  [5.4,3.085,-3.56,1.53,3.91,-2.75,1.34,25],
  [6.4,3.065,-3.32,1.54,3.86,-2.43,1.39,26],
  [7.3,3.05,-3.19,1.55,3.86,-2.42,1.38,27],
  [7.9,3.12,-3.16,1.53,3.98,-2.53,1.26,27],
  [8.40,3.34,-3.29,1.49,4.56,-2.99,1.11,26],
  [9.07,*at(old,9.07)]]
    return new + [key for key in old if key[0] > 9.07]
