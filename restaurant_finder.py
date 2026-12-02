from apis import yelp, twilio, gui
import customtkinter

##### EXTRA CREDIT OPTIONS
## Explain which you chose here...
#####

def main_menu():
    gui.clear()
    gui.print("Use the buttons to search for restaurants!")
    gui.print("Current selections:", user_selections["categories"])
    gui.print("Filter by:", user_selections["sort_order"])
    

def quit_program():
    # Don't modify this one unless you want to
    # change the behavior when quitting.
    app.destroy() 
    
def select_categories():
    gui.clear()
    user_selections["categories"] = []
    gui.print("Categories to select from:")
    categories = yelp.get_categories()
    for category in categories:
        gui.print(category)
    user_selection = gui.input("Choose a category!")

    if user_selection in categories:
        user_selections["categories"].append(user_selection)

    elif user_selection == None:
        main_menu()
        return None

    else:
        gui.popup("This category does not exist! Double check your spelling :)", title="Input Error", kind="warning")
            
    while user_selection != None:
        user_selection = gui.input("Choose another category, or click Ok to proceed with current selection")
        if user_selection == None:
            break
        elif user_selection in user_selections["categories"]:
            gui.popup("This category has already been selected", title="Repeat Error", kind="warning")
        elif user_selection in categories:
            user_selections["categories"].append(user_selection)
        else:
            gui.popup("This category does not exist! Double check your spelling :)", title="Input Error", kind="warning")

    main_menu()

def update_categories():
    gui.clear()
    gui.print("Current selections:", user_selections["categories"])
    response = gui.input("Would you like to add, remove, or clear categories?")
    categories = yelp.get_categories()
    while response != None:

        if user_selections["categories"] == []:
            gui.popup("There are no categories currently selected. Click the 'Select Categories' button to begin.", title="Selected Error", kind="warning")
            break
        
        elif response == "add":
            main_menu()
            gui.print("\nCategories to select from:")
            for category in categories:
                gui.print(category)
            category_to_add = gui.input("Select a category to add")
            if category_to_add in user_selections["categories"]:
                gui.popup("This category has already been added", title="Repeat Add Error", kind="warning")
            elif category_to_add in categories:
                user_selections["categories"].append(category_to_add)
                gui.popup("Category successfully added. To add another category, click the 'Update Category Selections' button again :)")
                break
            elif category_to_add == None:
                break
            else:
                gui.popup("This category does not exist! Double check your spelling :)", title="Add Error", kind="warning")

        elif response == "remove":
            category_to_remove = gui.input("Select a category to remove")
            if category_to_remove in user_selections["categories"]:
                user_selections["categories"].pop(user_selections["categories"].index(category_to_remove))
                gui.popup("Category successfully removed. To remove another category, click the 'Update Category Selections' button again.")
                break
            elif category_to_remove == None:
                break
            else:
                gui.popup("This category does not exist! Double check your spelling :)", title="Remove Error", kind="warning")

        elif response == "clear":
            clear_response = gui.input("Are you sure you would like to clear all of your current selections?")
            if clear_response == "yes":
                user_selections["categories"] = []
                gui.popup("Categories successfully cleared.")
                break
            elif clear_response == "no":
                break
            elif clear_response == None:
                break
            else:
                gui.popup("Please only enter 'yes' or 'no'.", title="Clear Error", kind="warning")

        else:
            gui.popup("Please only enter 'add', 'remove', or 'clear'", title="Update Error", kind="warning")
            response = gui.input("Would you like to add, remove, or clear categories?")

    main_menu()

    
    # 1. Allow user to select one or more categories using the
    #    yelp.get_categories() function
    # 2. Allow user to store / modify / retrieve categories
    #    in order to filter restaurants


def select_ordering():
    gui.clear()
    gui.print('Sort results by...')
    gui.print('best_match')
    gui.print('rating')
    gui.print('review_count')
    gui.print('distance')
    sort_filter = gui.input("What would you like to sort by?")
    while sort_filter != None:
        if sort_filter == 'best_match':
            break
        elif sort_filter == 'rating':
            break
        elif sort_filter == 'review_count':
            break
        elif sort_filter == 'distance':
            break
        else:
            gui.popup("Please only enter 'best_match', 'rating', 'review_count', or 'distance'", title="Types Error", kind="warning")
            sort_filter = gui.input("What would you like to sort by?")

    user_selections["sort_order"] = sort_filter
    main_menu()
    
    # Allow the user to determine how they want to sort the search results
    # Available options include: best_match, rating, review_count, distance.

def discover_new_restaurants():
    gui.clear()
    main_menu()
    location = gui.input("Select a location to search using city and state OR zip code (ex. 'Evanston, IL' or '90277')")

    if location == None:
        main_menu()
        return None
    elif user_selections["categories"] == []:
        main_menu()
        gui.print("\nNo categories have been selected to search.")
        return None

    gui.clear()
    gui.print("This location is invalid. To try another location, click the 'Discover New Restaurants' button.")

    selected_categories = user_selections["categories"][0]
    i = 1
    while i != len(user_selections["categories"]):
        selected_categories = selected_categories + "," + user_selections["categories"][i]
        i = i + 1
        
    user_selections["businesses"] = yelp.get_businesses(location, categories=selected_categories, sort_by=user_selections["sort_order"])
    results_to_display = yelp.generate_businesses_table(user_selections["businesses"])
    main_menu()
    gui.print('\nResults:')
    gui.print(results_to_display)
    
    search_more = gui.input("Would you like to learn more about one of these results?")
    while search_more != None:
        if search_more == "yes":
            specific_restaurant_index = (gui.numeric_input(1, 10, prompt="Which business would you like to learn more about? (enter the number associated with that business)") - 1)
            restaurant_reviews = yelp.get_reviews(user_selections["businesses"][specific_restaurant_index].get("id"))
            results_to_display = yelp.generate_business_table(user_selections["businesses"][specific_restaurant_index], reviews=restaurant_reviews)
            gui.clear()
            gui.print(results_to_display)
            ask_email = gui.input("Would you like to email these results?")
            while ask_email != None:
                if ask_email == "yes":
                    email_address = gui.input("Please enter a valid email address")
                    results_to_send = yelp.generate_business_table(user_selections["businesses"][specific_restaurant_index], reviews=restaurant_reviews, to_html=True)
                    did_it_send = twilio.send_email(email_address, subject="Restaurant Search Results", content=results_to_send)
                    if did_it_send == True:
                        gui.popup("Your results have been sent to " + email_address + " !")
                        break
                    else:
                        gui.popup("There was a problem sending your results to " + email_address + ". Consider using another email.")
                elif ask_email == "no":
                    gui.popup("Okay, your results will not be sent.")
                    break
                else:
                    gui.popup("Please only enter 'yes' or 'no'", title="Email Error", kind="warning")
                    ask_email = gui.input("Would you like to email these results?")
            break
        elif search_more == "no":
            gui.popup("Okay, your search is complete.")
            break
        else:
            gui.popup("Please only enter 'yes' or 'no'", title="Search More Error", kind="warning")
            search_more = gui.input("Would you like to learn more about one of these results?")

    # 1. Allow user to retrieve restaurant recommendations using the
    #    yelp.get_businesses() function
    # 2. Show them to the user
    # 3. Ask if they want to email the results to anyone


### GLOBAL VARIABLES
user_selections = {
    'categories': [],
    'sort_order': '',
    'businesses': {}
}

actions = {
    "Main Menu": main_menu,
    "Quit": quit_program,
    "Select Categories": select_categories,
    "Sort Results": select_ordering,
    "Discover New Restaurants": discover_new_restaurants,
    "Update Category Selections": update_categories
}

######### YOUR CODE ABOVE HERE #################################################
## DO NOT EDIT BELOW THIS LINE WITHOUT ASKING PROF. BAIN FIRST
app = customtkinter.CTk()
gui._setup_window(app, title="Yelp Explorer")
gui._setup_buttons(actions)
main_menu()
app.mainloop()
