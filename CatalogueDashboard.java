import java.awt.BorderLayout;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import java.io.FileWriter;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import javax.swing.ButtonGroup;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JRadioButton;
import javax.swing.JScrollPane;
import javax.swing.JTextArea;
import javax.swing.JTextField;
import javax.swing.SwingUtilities;
import java.io.PrintWriter;

/**
 * This class builds the main window (dashboard) using Swing.
 *
 * It wires up all the buttons and text fields so that, when the user
 * clicks something, it calls methods on the CatalogueManager and
 * shows the result in the text area.
 */
public class CatalogueDashboard extends JFrame {
    // Single manager object that does all the work with files and collections.
    private final CatalogueManager manager = new CatalogueManager();

    // This large text area in the middle shows all reports and messages.
    private final JTextArea outputArea = new JTextArea(22, 70);

    // Two small text fields for Task B.
    private final JTextField oclcField = new JTextField(16);
    private final JTextField genreField = new JTextField(16);

    // Radio buttons for selecting which category of items to work with.
    private final JRadioButton booksRadio = new JRadioButton("Books", true);
    private final JRadioButton dvdsRadio = new JRadioButton("DVDs");
    private final JRadioButton cdsRadio = new JRadioButton("CDs");

    // File names expected in a simple "data" folder that sits
    // next to the "New project" folder (so we use ../data).
    // Here we work with the SAMPLE files you currently have.
    private static final String BOOKS_FILE = "../data/Library Book Catalogue 2026-SAMPLE1-2 copy.txt";
    private static final String DVDS_FILE = "../data/Library DVD Catalogue 2026 - SAMPLE 1.txt";
    private static final String CDS_FILE = "../data/Library CD Catalogue 2026 - SAMPLE 1.txt";
    // You can later add the real loan records file in the same folder:
    private static final String LOANS_FILE = "../data/Library Loan Records 2026 - small Sample 1.txt";

    public CatalogueDashboard() {
        setTitle("Library Catalogue Dashboard");
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLayout(new BorderLayout());

        // Centre of the window: scrollable text area for output.
        outputArea.setEditable(false);
        add(new JScrollPane(outputArea), BorderLayout.CENTER);

        // Top of the window: panel with all the buttons and text fields.
        JPanel controls = buildControlsPanel();
        add(controls, BorderLayout.NORTH);

        pack();
        setLocationRelativeTo(null); // Centre on screen.

        // Try to load all catalogue files when the program starts.
        loadDataOnStart();
    }

    /**
     * Build the panel that holds all control buttons, radio buttons and text fields.
     */
    private JPanel buildControlsPanel() {
        JPanel panel = new JPanel(new GridBagLayout());
        GridBagConstraints gbc = new GridBagConstraints();
        gbc.insets = new Insets(4, 4, 4, 4);
        gbc.anchor = GridBagConstraints.WEST;

        JButton generateButton = new JButton("Generate Catalogue Report");
        JButton saveButton = new JButton("Save Report");
        JButton topLoansButton = new JButton("Show Top 10 Loans");

        // Row 0: main report buttons.
        gbc.gridx = 0;
        gbc.gridy = 0;
        panel.add(generateButton, gbc);
        gbc.gridx = 1;
        panel.add(saveButton, gbc);
        gbc.gridx = 2;
        panel.add(topLoansButton, gbc);

        // Group the radio buttons so only one can be selected at a time.
        ButtonGroup group = new ButtonGroup();
        group.add(booksRadio);
        group.add(dvdsRadio);
        group.add(cdsRadio);

        JButton showGenresButton = new JButton("Show Genres");

        // Row 1: radio buttons + "Show Genres" for Task B (part 1).
        gbc.gridx = 0;
        gbc.gridy = 1;
        panel.add(booksRadio, gbc);
        gbc.gridx = 1;
        panel.add(dvdsRadio, gbc);
        gbc.gridx = 2;
        panel.add(cdsRadio, gbc);
        gbc.gridx = 3;
        panel.add(showGenresButton, gbc);

        JButton findItemButton = new JButton("Find Item");

        // Row 2: OCLC search field + button.
        gbc.gridx = 0;
        gbc.gridy = 2;
        panel.add(new JLabel("Enter OCLC number:"), gbc);
        gbc.gridx = 1;
        gbc.gridwidth = 2;
        panel.add(oclcField, gbc);
        gbc.gridwidth = 1;
        gbc.gridx = 3;
        panel.add(findItemButton, gbc);

        JButton findTitlesButton = new JButton("Find Titles");

        // Row 3: genre search field + button.
        gbc.gridx = 0;
        gbc.gridy = 3;
        panel.add(new JLabel("Enter genre:"), gbc);
        gbc.gridx = 1;
        gbc.gridwidth = 2;
        panel.add(genreField, gbc);
        gbc.gridwidth = 1;
        gbc.gridx = 3;
        panel.add(findTitlesButton, gbc);

        // === Wire up button actions ===

        // Task A – full catalogue report.
        generateButton.addActionListener(e -> outputArea.setText(manager.generateCatalogueReport()));

        // Save whatever text is currently visible in the output area.
        saveButton.addActionListener(e -> saveCurrentReport());

        // Task B – show all genres for the selected category.
        showGenresButton.addActionListener(e -> {
            String category = getSelectedCategory();
            outputArea.setText(manager.showGenresByCategory(category));
        });

        // Task B – look up a single item by its OCLC number.
        findItemButton.addActionListener(e -> {
            String oclc = oclcField.getText().trim();
            if (oclc.isEmpty()) {
                outputArea.setText("Please enter an OCLC number.");
                return;
            }

            LibraryItem item = manager.findByOclc(oclc);
            if (item == null) {
                outputArea.setText("No Such Record Was Found!");
            } else {
                outputArea.setText(item.toString());
            }
        });

        // Task B – find all titles that match a given genre.
        findTitlesButton.addActionListener(e -> {
            String genre = genreField.getText().trim();
            if (genre.isEmpty()) {
                outputArea.setText("Please enter a genre.");
                return;
            }
            outputArea.setText(manager.findTitlesByGenre(genre));
        });

        // Task C – top 10 loans for each category.
        topLoansButton.addActionListener(e -> {
            try {
                outputArea.setText(manager.top10LoansReport(LOANS_FILE));
            } catch (IOException ex) {
                outputArea.setText("Could not read loan file: " + ex.getMessage());
            }
        });

        return panel;
    }

    /**
     * Helper method used by Task B radio buttons.
     */
    private String getSelectedCategory() {
        if (booksRadio.isSelected()) {
            return "Books";
        }
        if (dvdsRadio.isSelected()) {
            return "DVDs";
        }
        return "CDs";
    }

    /**
     * Try to load all catalogue files when the program starts.
     * Any error message is shown inside the main text area.
     */
    private void loadDataOnStart() {
        try {
            manager.loadCatalogueFiles(BOOKS_FILE, DVDS_FILE, CDS_FILE);
            outputArea.setText("Data loaded. Total items: " + manager.getTotalItems());
        } catch (IOException ex) {
            // If something goes wrong, show a simple message in the text area.
            outputArea.setText("Could not load catalogue files.\n"
                    + "Please check that the sample files exist at:\n"
                    + BOOKS_FILE + "\n"
                    + DVDS_FILE + "\n"
                    + CDS_FILE + "\n\n"
                    + "Error: " + ex.getMessage());
        }
    }

    /**
     * Save whatever text is currently in the output area to a file
     * in the current working directory (Task A).
     */
    private void saveCurrentReport() {
        String text = outputArea.getText();
        if (text == null || text.trim().isEmpty()) {
            JOptionPane.showMessageDialog(this, "Nothing to save.");
            return;
        }

        String fileName = "catalogue_report.txt";
        try (PrintWriter writer = new PrintWriter(new FileWriter(fileName))) {
            writer.print(text);
            JOptionPane.showMessageDialog(this,
                    "Report saved to file: " + fileName);
        } catch (IOException ex) {
            JOptionPane.showMessageDialog(this,
                    "Could not save report: " + ex.getMessage());
        }
    }

    public static void main(String[] args) {
        // Make sure Swing code runs on the Event Dispatch Thread.
        SwingUtilities.invokeLater(() -> new CatalogueDashboard().setVisible(true));
    }
}
