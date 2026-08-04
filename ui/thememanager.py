class ThemeManager:

    @staticmethod
    def dark():

        return """
        QWidget{

            background:#1B1F27;
            color:white;
            font-size:10pt;

        }

        QListWidget{

            background:#252B36;
            border:none;
            padding:6px;

        }

        QListWidget::item{

            padding:8px;
            border-radius:6px;

        }

        QListWidget::item:selected{

            background:#FFB000;
            color:black;

        }

        QLineEdit{

            background:#303744;
            border:1px solid #404754;
            border-radius:8px;
            padding:6px;

        }

        QLabel{

            font-size:13pt;
            font-weight:bold;

        }
        """
