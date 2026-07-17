import matplotlib.pyplot as plt
A = [24,22,25,23,24] # 5 Data points
B = [21,22,23,24,25]
C = [1,2,3,4,5]

import matplotlib.pyplot as plt
plt.subplot(221) #  rows , column, graph number
plt.scatter(C,A, color = 'Red', marker = 'D', label = 'Person A')
plt.xlabel('Months')
plt.ylabel('Products Sold')
plt.title('Sales performance of A')
plt.legend() # to display values entered in label --> legend is required
plt.grid()

plt.subplot(222) # rows , column, graph number
plt.plot(C,A, color = 'Red', label = 'Person A') # line plot

plt.xlabel('Months')
plt.ylabel('Products Sold')
plt.title('Sales performance of A')
plt.legend() # to display values entered in label --> legend is required
plt.grid()

plt.show()