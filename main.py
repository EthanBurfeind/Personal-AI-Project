# code to run all of walter from one script 
#----Imports Voice Availibility-----# 


import queue
import re
from pathlib import Path

import numpy as np
import pyttsx3
import requests
import sounddevice as sd
import yaml
from faster_whisper import WhisperModel
