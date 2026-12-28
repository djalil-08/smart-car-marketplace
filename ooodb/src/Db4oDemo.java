import com.db4o.*;
import com.db4o.query.*;
import model.*;

/** Object-Oriented Database part (db4o).
 *  Demonstrates CRUD + the three db4o query modes:
 *    1. QBE   (Query By Example)
 *    2. SODA  (Simple Object Database Access)
 *    3. Native Queries (plain Java predicates)
 *  and the Vehicle -> NewVehicle / UsedVehicle inheritance.
 *
 *  From ooodb, compile with:
 *    javac -cp "lib/db4o-7.2.44.10827-java1.2.jar" -d out src\*.java
 *  Then run with:
 *    java -cp "out;lib/db4o-7.2.44.10827-java1.2.jar" Db4oDemo */
public class Db4oDemo {

    private static final String DB_FILE = "scms.db4o";

    public static void main(String[] args) {
        new java.io.File(DB_FILE).delete();          // fresh start for the demo

        ObjectContainer db = Db4o.openFile(Db4o.newConfiguration(), DB_FILE);
        try {
            seed(db);
            System.out.println("=== 1. All vehicles (polymorphic query) ===");
            queryAllVehicles(db);

            System.out.println("\n=== 2. Only used vehicles (subclass query) ===");
            queryUsedVehicles(db);

            System.out.println("\n=== 3. QBE: find vehicle by brand 'Toyota' ===");
            queryByExample(db);

            System.out.println("\n=== 4. SODA: vehicles cheaper than 2,000,000 DZD ===");
            querySoda(db);

            System.out.println("\n=== 5. Native query: used cars with no accident ===");
            queryNative(db);

            System.out.println("\n=== 6. Update + delete ===");
            updateAndDelete(db);
        } finally {
            db.close();
        }
    }

    // ---------- CREATE ----------
    static void seed(ObjectContainer db) {
        Supplier s1 = new Supplier(1, "AutoImport DZ", "0555-111-222", "Algiers");
        Supplier s2 = new Supplier(2, "Premium Motors", "0666-333-444", "Oran");

        Vehicle v1 = new NewVehicle(1, "Renault", "Clio", 2025, 2200000, "Blue", s1, 36);
        Vehicle v2 = new UsedVehicle(2, "Toyota", "Corolla", 2019, 1450000, "Silver", 68000, s2, 2, false);
        Vehicle v3 = new UsedVehicle(3, "Volkswagen", "Golf", 2017, 1250000, "Black", 120000, s2, 3, true);

        Customer c1 = new Customer(1, "Amine", "Benali", "0551-100-200", "amine.b@mail.dz", "Algiers");
        Customer c2 = new Customer(2, "Lina", "Haddad", "0662-300-400", "lina.h@mail.dz", "Oran");

        Employee e1 = new Employee(1, "Karim Sales", "sales", "0770-000-002");

        // persistence by reachability: storing the Sale also stores
        // customer, vehicle, employee automatically
        db.store(new Purchase(1, 1700000, s1, v1));
        db.store(new Purchase(2, 1150000, s2, v2));
        db.store(new Purchase(3,  950000, s2, v3));
        db.store(new Sale(1, 1450000, c1, v2, e1, "bank_transfer"));
        db.store(new Sale(2, 2400000, c2, v1, e1, "financing"));
        db.commit();
        System.out.println("Seed data stored.\n");
    }

    // ---------- QUERIES ----------
    static void queryAllVehicles(ObjectContainer db) {
        // query(Vehicle.class) is POLYMORPHIC: returns NewVehicle AND UsedVehicle
        ObjectSet result = db.query(Vehicle.class);
        while (result.hasNext()) {
            Vehicle v = (Vehicle) result.next();
            System.out.println("  " + v);
        }
    }

    static void queryUsedVehicles(ObjectContainer db) {
        ObjectSet result = db.query(UsedVehicle.class);
        while (result.hasNext()) {
            UsedVehicle v = (UsedVehicle) result.next();
            System.out.println("  " + v);
        }
    }

    static void queryByExample(ObjectContainer db) {
        Vehicle prototype = new Vehicle();
        prototype.setBrand("Toyota");
        // NB: fields left null/0 are "wildcards"; only brand is matched
        ObjectSet result = db.queryByExample(prototype);
        while (result.hasNext()) {
            Vehicle v = (Vehicle) result.next();
            System.out.println("  " + v);
        }
    }

    static void querySoda(ObjectContainer db) {
        Query q = db.query();
        q.constrain(Vehicle.class);
        q.descend("price").constrain(2000000.0).smaller();
        ObjectSet result = q.execute();
        while (result.hasNext()) {
            Vehicle v = (Vehicle) result.next();
            System.out.println("  " + v);
        }
    }

    static void queryNative(ObjectContainer db) {
        ObjectSet result = db.query(new Predicate() {
            public boolean match(UsedVehicle v) {
                return !v.hasAccidentHistory();
            }
        });
        while (result.hasNext()) {
            UsedVehicle v = (UsedVehicle) result.next();
            System.out.println("  " + v);
        }
    }

    // ---------- UPDATE & DELETE ----------
    static void updateAndDelete(ObjectContainer db) {
        // UPDATE: fetch, modify, store again
        ObjectSet found = db.query(new Predicate() {
            public boolean match(Vehicle v) {
                return v.getVehicleId() == 3;
            }
        });
        if (found.hasNext()) {
            Vehicle v = (Vehicle) found.next();
            v.setStatus("reserved");
            db.store(v);                 // re-store the modified object
            System.out.println("  Updated: " + v);
        }

        // DELETE the Golf (vehicle id 3) and its purchase record
        ObjectSet purchases = db.query(new Predicate() {
            public boolean match(Purchase p) {
                return p.getVehicle().getVehicleId() == 3;
            }
        });
        while (purchases.hasNext()) {
            Purchase p = (Purchase) purchases.next();
            db.delete(p);
            System.out.println("  Deleted purchase: " + p);
        }
        db.commit();
    }
}
