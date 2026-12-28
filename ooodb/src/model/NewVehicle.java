package model;

/** Subclass: a brand-new vehicle, with warranty information. */
public class NewVehicle extends Vehicle {
    private int warrantyMonths;

    public NewVehicle() {}

    public NewVehicle(int vehicleId, String brand, String model, int year,
                      double price, String color, Supplier supplier,
                      int warrantyMonths) {
        // new car => mileage is always 0 (mirrors the SQL business rule)
        super(vehicleId, brand, model, year, price, color, 0, supplier);
        this.warrantyMonths = warrantyMonths;
    }

    public int getWarrantyMonths() { return warrantyMonths; }

    @Override
    public String toString() {
        return "NEW " + super.toString() + String.format(" - warranty %d months", warrantyMonths);
    }
}
