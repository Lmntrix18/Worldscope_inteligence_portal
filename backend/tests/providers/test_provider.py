from WorldBankProvider import WorldBankProvider

caller=WorldBankProvider()

output=caller.fetch_observations('IND','SP','2020','2023')

print(output)