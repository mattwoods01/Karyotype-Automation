import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.ticker import FuncFormatter


# Create or load your correlation matrix (example provided)

def generate_graph(correlation_matrix, folder_name):
    # Create a heatmap using Seaborn
    plt.figure(figsize=(10, 8))

    colors = ['red', 'green']  # Define three colors for below 0.95, 0.95 to 1, and above 1
    color_bounds = [95, 1]  # Adjust the color bounds

    cmap = sns.color_palette(colors, as_cmap=True)
    sns.heatmap(correlation_matrix, annot=True, fmt=".2f", cmap=cmap, center=95, vmin=0, vmax=100)

    colorbar = plt.gca().collections[0].colorbar
    colorbar.set_ticks(color_bounds)

    # Add labels and title
    plt.title('Correlation Heatmap')
    plt.xlabel('Variables')
    plt.ylabel('Variables')


    plt.savefig(f'{folder_name}/Correlation Heatmap', bbox_inches='tight')
    # Show the heatmap
    # plt.show()


