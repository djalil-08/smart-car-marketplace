package model;

/** Subclass: a second-hand vehicle, with owner history. */
public class UsedVehicle extends Vehicle {
    private int  previousOwners;
    private boolean accidentHistory;

    public UsedVehicle() {}

    public UsedVehicle(int vehicleId, String brand, String model, int year,
                       double price, String color, int mileage, Supplier supplier,
                       int previousOwners, boolean accidentHistory) {
        super(vehicleId, brand, model, year, price, color, mileage, supplier);
        this.previousOwners  = previousOwners;
        this.accidentHistory = accidentHistory;
    }

    public int  getPreviousOwners()  { return previousOwners; }
    public boolean hasAccidentHistory(){ return accidentHistory; }

    /** Business "method" - risk score, same idea as the ORDB function. */
    public int riskScore() {
        int risk = previousOwners * 10;
        if (accidentHistory) risk += 30;
        return risk;
    }

    @Override
    public String toString() {
        return "USED " + super.toString()
             + String.format(" - owners: %d, accidents: %s, risk: %d",
                             previousOwners, accidentHistory, riskScore());
    }
}
