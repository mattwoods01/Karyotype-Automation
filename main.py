import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Border, Side, Font

class CORRELATIONS:
    def __init__(self, folder_name):
        self.folder_name = folder_name
        self.combined_df = None
        self.comparison_results = None
        self.reference_col = None
        self.reference_col_values = None
        self.reference_df = None
        self.reference_ls = []
        self.excel_name = f'{folder_name}/Output.xlsx'

    def add_file_to_dataframe(self, file_name, is_reference=False):
        """
        add file to dataframe.  used in cases with m ultiple files.  check for reference file
        """

        df = pd.read_csv(file_name, delimiter='\t', low_memory=False)  # Adjust delimiter and options as needed

        columns_to_exclude = ['Chr', 'Position']

        try:
            df = df.drop(columns=columns_to_exclude)

        except:
            return "Required headers not found,  Please upload txt file "

        if is_reference:
            self.reference_df = df.drop(columns=['Probeset ID'])
            self.reference_col = self.reference_df.columns

        if self.combined_df is None:
            self.combined_df = df

        else:
            self.combined_df = pd.merge(self.combined_df, df, how='outer', on='Probeset ID')

    def calculate_correlation(self, column1, column2, is_reference=False):
        """
        Calculate correlation values based off complete dataframe
        """
        test = pd.concat([self.combined_df[column1], self.combined_df[column2]], axis=1)
        test = test.dropna()
        mask = (test == 'NoCall').any(axis=1)
        test = test[~mask]
        test_match = (test.iloc[:,0] == test.iloc[:,1]).astype(int)
        match_list = test_match.tolist()
        average = sum(match_list) / len(match_list) * 100

        if is_reference:
            self.reference_df.loc[column1, column2] = average
            self.reference_df.loc[column2, column1] = average

            self.reference_df.loc[column1, column1] = 100
            self.reference_df.loc[column2, column2] = 100
 
        else:
            self.comparison_results.loc[column1, column2] = average

    def format_excel(self):
        """
        format excel which contains correlations
        """
        self.combined_df = self.combined_df.drop(columns=['Probeset ID'])
    
        if self.reference_col is None:
            self.comparison_results = pd.DataFrame(columns=self.combined_df.columns,
                                                   index=self.combined_df.columns)

            for column1 in self.combined_df.columns:
                for column2 in self.combined_df.columns:
                   self.calculate_correlation(column1, column2)

            try:
                modify_header = lambda x: x.split('_')[0]
                self.comparison_results.rename(columns=modify_header, inplace=True)
                self.comparison_results.rename(index=modify_header, inplace=True)

            except:
                pass
            
            finally:
                self.comparison_results.round(2)
                self.comparison_results.to_excel(self.excel_name)

        else:
            for column1 in self.combined_df.columns:
                self.reference_df = pd.DataFrame(columns=[self.reference_col[0], column1],
                                                index=[self.reference_col[0], column1])
                
                self.calculate_correlation(column1, self.reference_col, True)
            
                try:
                    modify_header = lambda x: x.split('_')[0]
                    self.reference_df.rename(columns=modify_header, inplace=True)
                    self.reference_df.rename(index=modify_header, inplace=True)

                except:
                    pass

                finally:
                    self.reference_df.round(2)
                    self.reference_ls.append(self.reference_df)

            with pd.ExcelWriter(self.excel_name, engine='openpyxl') as writer:
                startrow = 0
                startcol = 0

                for dataframe in self.reference_ls:
                    dataframe.to_excel(writer, sheet_name='Sheet1', startrow=startrow, startcol=startcol, index=True, header=True)
                    startrow += (dataframe.shape[0] + 2)  

        thin_border = Border(left=Side(style='thin', color='000000'),
                     right=Side(style='thin', color='000000'),
                     top=Side(style='thin', color='000000'),
                     bottom=Side(style='thin', color='000000'))
                 
        bold_font = Font(bold=True)

        workbook = load_workbook(self.excel_name)
        worksheet = workbook.active
        for row in worksheet.iter_rows(min_row=2, max_row=worksheet.max_row, min_col=2, max_col=worksheet.max_column):
            for cell_in_row in row:
                cell_in_row.font = bold_font
                try:
                    if cell_in_row.value >= 95:        
                        cell_in_row.fill = PatternFill(start_color='02994b', fill_type='solid')
                    elif cell_in_row.value < 95:
                        cell_in_row.fill = PatternFill(start_color='FF0000', fill_type='solid')

                    if isinstance(cell_in_row.value, (int, float)):
                        cell_in_row.value = f"{cell_in_row.value:.2f}%"

                    cell_in_row.border = thin_border

                except:
                    pass

        workbook.save(self.excel_name)

    def generate_graph(self):
        """
        generate graph
        """
        plt.figure(figsize=(20, 20))

        colors = ['red', 'green']  
        color_bounds = [95, 1]  

        cmap = sns.color_palette(colors, as_cmap=True)
        sns.heatmap(self.comparison_results.astype(float), annot=True, fmt=".2f", cmap=cmap, center=95, vmin=0, vmax=100)

        colorbar = plt.gca().collections[0].colorbar
        colorbar.set_ticks(color_bounds)

        plt.title('Correlation Heatmap')
        plt.xlabel('Variables')
        plt.ylabel('Variables')

        plt.savefig(f'{self.folder_name}/Correlation Heatmap')