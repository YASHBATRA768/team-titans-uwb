# team-titans-uwb
author-yash batra

WORKING


. Takes the raw serial data of UWB-anchor 


. Extract D and A value and filter it using low-pass filter and median filter


. Send the 'D' and 'A' valued to Rpi over UDP (the frequency at which it is sending data will be same as at what rate the    anchor is receiving)



HOW 'A'(ANGLE) IS CALCULATED ?
![alt text](image.png)

assuming the s(distance between two antennas is 18mm-20mm) and uwb is opearating on Channel 5

HOW LOW-PASS FILTER WORKS?


main logic


filtered_dist += alpha_d * (m_d - filtered_dist)


the alpha value in the code is 0.08 means we are telling RPi ,after filtering the values, that trust the new uwb readings only 8% and trust old values 92% so if at any point uwb gltiches , drone will remain calm or mostly ignore it cause it is moving only 8% towards new readings.
