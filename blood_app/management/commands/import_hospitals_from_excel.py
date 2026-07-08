import pandas as pd
from django.core.management.base import BaseCommand
from blood_app.models import Hospital


class Command(BaseCommand):
    help = 'Import hospital data from Excel file'

    def add_arguments(self, parser):
        parser.add_argument(
            'excel_file',
            type=str,
            help='Path to the Excel file containing hospital data'
        )

    def handle(self, *args, **options):
        excel_file = options['excel_file']

        try:
            # Read Excel file
            df = pd.read_excel(excel_file)

            # Verify required columns
            required_columns = ['Hospital Name', 'Taluk', 'Type']
            missing_columns = [col for col in required_columns if col not in df.columns]

            if missing_columns:
                self.stdout.write(
                    self.style.ERROR(f'Missing required columns: {", ".join(missing_columns)}')
                )
                self.stdout.write(
                    self.style.WARNING('Excel file should have columns: Hospital Name, Taluk, Type, Address (optional), Contact Number (optional), Email (optional)')
                )
                return

            created_count = 0
            updated_count = 0
            error_count = 0

            for idx, row in df.iterrows():
                try:
                    name = row['Hospital Name'].strip()
                    city = row['Taluk'].strip()
                    hospital_type = row['Type'].strip()
                    address = row.get('Address', name).strip() if 'Address' in df.columns else name
                    contact_number = row.get('Contact Number', '').strip() if 'Contact Number' in df.columns else ''
                    email = row.get('Email', '').strip() if 'Email' in df.columns else ''

                    # Handle empty contact and email
                    if not contact_number:
                        contact_number = '0000000000'
                    if not email:
                        email = f'hospital_{idx}@example.com'

                    hospital, created = Hospital.objects.get_or_create(
                        name=name,
                        defaults={
                            'city': city,
                            'address': address,
                            'contact_number': contact_number,
                            'email': email,
                            'hospital_type': hospital_type,
                        }
                    )

                    if created:
                        created_count += 1
                    else:
                        # Update existing hospital
                        hospital.city = city
                        hospital.address = address
                        hospital.contact_number = contact_number
                        hospital.email = email
                        hospital.hospital_type = hospital_type
                        hospital.save()
                        updated_count += 1

                except Exception as e:
                    error_count += 1
                    self.stdout.write(
                        self.style.ERROR(f'Error processing row {idx + 1}: {str(e)}')
                    )

            self.stdout.write(
                self.style.SUCCESS(
                    f'\nImport Complete!\n'
                    f'Created: {created_count} hospitals\n'
                    f'Updated: {updated_count} hospitals\n'
                    f'Errors: {error_count}'
                )
            )

        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'Excel file not found: {excel_file}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error reading Excel file: {str(e)}'))
