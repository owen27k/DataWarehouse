from ParseJSON import ParseJSON
from ParseSQL import ParseSQL
from ParseCSV import ParseCSV
from ExportODS import ExportODS

class DataAnalyticsAssignment2:

    def __init__(self):
        sqlParser = ParseSQL()
        csvParser = ParseCSV()
        jsonParser = ParseJSON()
        export = ExportODS()

        sqlParser.parseSQL()
        csvParser.parseCSV()
        jsonParser.parseJSON()
        export.buildTables()
        export.exportODS()


main = DataAnalyticsAssignment2()
